import { useCallback, useEffect, useRef, useState } from "react";
import { useTranscribeMutation, useTtsMutation } from "../api";
import { pickRecordingType, filenameFor, audioConstraints, toSpeechText } from "./helpers";
import { TTS_CLIP_GAP_MS } from "../constants";

// ============================ TTS — the OUTPUT adapter ============================
// SpeechSynthesis + SpeechSynthesisUtterance ARE in TypeScript's DOM lib, so no extra typing.
//
// Phase 5 polish: a bare `new SpeechSynthesisUtterance(text)` uses the OS *default* voice, which
// usually sounds robotic. Two levers make it better, and BOTH stay entirely inside this OUTPUT
// edge adapter — nothing above speak() (App.tsx's `speak(res.message)` calls) changes:
//   1. VOICE  — many OSes ship neural voices (Windows "… (Natural)", Chrome "Google …"). Pick one.
//   2. RATE / PITCH — tune delivery so it reads like an interviewer, not a screen reader.
//
// The prefs live at MODULE scope (below) so the two speak() call sites don't have to thread them
// through — the voice picker calls setVoicePrefs(), speak() reads them. Same seam, richer knobs.

type VoicePrefs = { voiceURI: string | null; rate: number; pitch: number };

// Sensible defaults: system-default voice until a preferred one is chosen; natural cadence.
let voicePrefs: VoicePrefs = { voiceURI: null, rate: 1, pitch: 1 };

// The UI (or App's auto-pick on mount) updates the shared prefs. Partial so callers can set just
// `rate`, just `voiceURI`, etc. without clobbering the rest.
export function setVoicePrefs(patch: Partial<VoicePrefs>): void {
    voicePrefs = { ...voicePrefs, ...patch };
}

// The two TTS engines the user can choose between: "openai" = neural /api/tts (spends tokens),
// "browser" = free local SpeechSynthesis (robotic, good for debugging). useSpeak(engine) dispatches.
export type TtsEngine = "openai" | "browser";

// ============================ Phase F — useSpeak() (engine-switchable TTS) ============================
// speak() used to be a bare module function driving the OS SpeechSynthesis. Phase F routes TTS
// through OUR /api/tts proxy, and per the "one place HTTP lives" rule that call goes through RTK
// Query (useTtsMutation) — the same path the transcribe adapter takes. RTK Query hooks can only be
// called during render, so speak() becomes a HOOK: useSpeak() returns the imperative speak(text) fn.
//
// THE CONTRACT IS PRESERVED WHERE IT MATTERS — the CALL SITES. App.tsx changes exactly ONE line
// (`const speak = useSpeak()` instead of `import { speak }`); after that every `speak(res.message)`
// is byte-for-byte the same and the loop still never learns the interviewer's turn was spoken. Auth
// (the Bearer JWT) and the origin come FREE from api.ts's prepareHeaders/baseUrl — no token handling
// lives here. That centralization is the whole reason this beats a raw fetch in a module function.
// ---- Segments ----
// A reply can be spoken as SEVERAL clips in order (the interviewer's remark, then the question), and the
// caller learns the instant each one STARTS via onSegmentStart(i). That's how voice mode switches its
// headline from the remark to the question exactly when the voice gets there: a real start event per
// clip, not a guess from playback progress. A single-text speak() is just a one-segment sequence.
//
// THE RULE: every index's callback fires exactly once, in order, on EVERY path (played, failed to
// synthesize, failed to play, empty, superseded). A callback that never fires leaves a "thinking…"
// bubble hanging, so failures reveal instead of stalling.
type Segment = { index: number; text: string }; // a non-empty spoken segment and its caller-side index

export function useSpeak(engine: TtsEngine): {
    speak: (text: string, onReady?: () => void) => void;
    speakSequence: (segments: string[], onSegmentStart: (index: number) => void) => void;
    speaking: boolean;
} {
    const [tts] = useTtsMutation();
    // ONE flag for the whole audible window: on when a sequence starts (so the synth wait counts), off
    // when its LAST segment ends or fails. Not `isLoading || playing`: with two clips the mic would unlock
    // in the gap between them, and with parallel synth requests RTK's isLoading only tracks the latest.
    const [active, setActive] = useState(false);
    // Bumped by every speakSequence. A step that sees a newer value belongs to a superseded sequence
    // (barge-in): it stops advancing and must not touch `active`, which the newer sequence now owns.
    const seqRef = useRef(0);
    // Barge-in + leak-free cleanup: hold the playing clip AND its object URL together, so replacing
    // it can revoke the url it's dropping. pause() never fires `ended`, so an interrupted clip can't
    // self-clean via onended — pairing the url here is what closes that leak. A ref (not state)
    // because nothing renders it. `interrupt` ends the clip's sequence when a NEWER one pauses it
    // (that pause means no `ended`, so the old sequence would otherwise never reveal its later segments).
    const currentRef = useRef<{ audio: HTMLAudioElement; url: string; interrupt: () => void } | null>(null);
    // Cancels a DEFERRED first browser utterance (one still waiting on `voiceschanged`, below) if a newer
    // speak supersedes it before it starts — barge-in for that wait window. null when nothing is pending.
    const pendingBrowserSpeakRef = useRef<(() => void) | null>(null);

    // --- Engine A: OpenAI neural TTS (spends tokens).
    // 1. Start EVERY segment's synthesis at once, so the question clip is usually ready by the time the
    //    remark ends (no extra gap), and the first clip waits only on its own, shorter synth.
    // 2. Play the clips one after another: await clip k, stop whatever's still playing (barge-in), play,
    //    reach(k) the moment play() resolves, and on `ended` move to k+1.
    // 3. A clip that failed to synthesize or play is revealed anyway and skipped.
    // 4. After the last clip: reach the end (any trailing empty segments) and drop `active`.
    // A synth error for a NEW line never stops the clip still playing; only a ready new clip replaces it.
    const speakOpenAI = useCallback((segments: Segment[], reach: (index: number) => void, done: () => void, seq: number): void => {
        const clips = segments.map((s) =>
            tts({ text: s.text }).unwrap().catch((e) => {
                console.error(e)
                return null // synth failed -> this segment just has no audio
            }),
        )

        const playFrom = async (k: number): Promise<void> => {
            if (seqRef.current !== seq) { done(); return } // superseded -> reveal the rest, stop
            if (k >= segments.length) { done(); return }
            const blob = await clips[k]
            if (seqRef.current !== seq) { done(); return }
            if (!blob) {
                reach(segments[k].index)
                return playFrom(k + 1)
            }

            // BARGE-IN: stop an older sequence's clip still playing and revoke ITS url now, since pause()
            // means its onended never runs to clean up; interrupt() ends that sequence. (This sequence's
            // own previous clip already cleared the ref in its onended.)
            if (currentRef.current) {
                const previous = currentRef.current
                currentRef.current = null
                previous.audio.pause()
                URL.revokeObjectURL(previous.url)
                previous.interrupt()
            }

            const url = URL.createObjectURL(blob)
            const audio = new Audio(url)
            audio.onended = () => {
                URL.revokeObjectURL(url)
                if (currentRef.current?.audio === audio) currentRef.current = null
                // A beat before the NEXT clip (none after the last, so the mic unlocks right away).
                // `active` stays on through the pause; a sequence superseded during it is caught by
                // playFrom's token check when the timer fires.
                if (k + 1 < segments.length) window.setTimeout(() => playFrom(k + 1), TTS_CLIP_GAP_MS)
                else playFrom(k + 1)
            }
            currentRef.current = { audio, url, interrupt: done }
            try {
                await audio.play()
                reach(segments[k].index) // playing NOW -> reveal this segment as its voice starts
            } catch (e) {
                // Autoplay blocked / interrupted before playback -> no `ended` will come; revoke and move on.
                console.error(e)
                URL.revokeObjectURL(url)
                if (currentRef.current?.audio === audio) currentRef.current = null
                reach(segments[k].index)
                playFrom(k + 1)
            }
        }
        playFrom(0)
    }, [tts]);

    // --- Engine B: browser SpeechSynthesis (FREE, robotic). The token-saving / debug option. No network:
    // every segment is queued as its own utterance and the browser plays them in order; each one's
    // `start` event reaches its segment. Reads the shared voicePrefs the auto-pick effect sets.
    const speakBrowser = useCallback((segments: Segment[], reach: (index: number) => void, done: () => void): void => {
        if (!("speechSynthesis" in window)) { done(); return } // unsupported -> just reveal the text
        const synth = window.speechSynthesis
        // Barge-in: drop any utterance still queued/speaking AND any first utterance still WAITING on
        // voices (below), so a newer line supersedes cleanly. cancel() fires the old utterances'
        // onerror, which reveals whatever they hadn't reached yet.
        pendingBrowserSpeakRef.current?.()
        pendingBrowserSpeakRef.current = null
        synth.cancel()

        // Build + queue, resolving the voice off the LIVE list at the moment we actually speak. Prefer
        // the explicitly-set voicePrefs (auto-pick effect / a picker); else fall back to the same
        // pickPreferredVoice heuristic so we still get a good voice, not the OS default.
        const speakNow = () => {
            const voices = synth.getVoices()
            const chosen = voices.find(v => v.voiceURI === voicePrefs.voiceURI) ?? pickPreferredVoice(voices)
            segments.forEach((s, k) => {
                const utterance = new SpeechSynthesisUtterance(s.text)
                if (chosen) utterance.voice = chosen
                utterance.rate = voicePrefs.rate
                utterance.pitch = voicePrefs.pitch
                const last = k === segments.length - 1
                utterance.onstart = () => reach(s.index) // reveal this segment as its speech begins
                utterance.onend = () => { if (last) done() }
                // reveal even if it fails to speak; a failed LAST one ends the sequence
                utterance.onerror = () => { reach(s.index); if (last) done() }
                synth.speak(utterance)
            })
        }

        // getVoices() is populated ASYNCHRONOUSLY and is often [] for the very first call right after
        // load — which is exactly the first interview question, so speaking then uses the OS default.
        // If the list isn't ready, DEFER until `voiceschanged` actually reports voices (with a timeout
        // fallback so we never hang if the event doesn't come), then speak with the preferred voice.
        if (synth.getVoices().length > 0) {
            speakNow()
            return
        }
        let settled = false
        const finish = (proceed: boolean) => {
            if (settled) return
            settled = true
            synth.removeEventListener("voiceschanged", onVoices)
            window.clearTimeout(timer)
            pendingBrowserSpeakRef.current = null
            if (proceed) speakNow()
            else done() // superseded before speaking -> reveal the text so the bubble doesn't hang
        }
        const onVoices = () => { if (synth.getVoices().length > 0) finish(true) }
        const timer = window.setTimeout(() => finish(true), 1500) // fallback: speak anyway, best-effort voice
        synth.addEventListener("voiceschanged", onVoices)
        pendingBrowserSpeakRef.current = () => finish(false) // barge-in canceller for the wait window
    }, []);

    // Speak `segments` in order; onSegmentStart(i) fires as segment i's voice starts. Dispatches on the
    // engine with the SAME contract either way, so the page stays engine-blind (the edge-adapter thesis).
    //   1. Strip markdown per segment, HERE, once for both engines: `code` / *emphasis* marks are for
    //      the eye, and a voice reads them out literally ("backtick … backtick").
    //   2. Drop segments left empty (all code): they're never voiced, and reach() reveals them in order
    //      when a later segment starts or the sequence ends.
    //   3. Nothing left to say -> reveal everything now (an empty utterance may never fire onstart).
    //   4. Otherwise claim the sequence token, raise `active`, and hand off to the engine.
    const speakSequence = useCallback((texts: string[], onSegmentStart: (index: number) => void): void => {
        // reach(i) fires every not-yet-fired callback up to and including i, in order, so each index
        // fires exactly once whatever path got there (played, failed, skipped as empty, superseded).
        let fired = 0
        const reach = (index: number) => {
            while (fired <= index) {
                onSegmentStart(fired)
                fired++
            }
        }

        const segments: Segment[] = []
        texts.forEach((text, index) => {
            const spoken = toSpeechText(text)
            if (spoken) segments.push({ index, text: spoken })
        })
        if (segments.length === 0) { reach(texts.length - 1); return }

        seqRef.current++
        const seq = seqRef.current
        // The end of THIS sequence: reveal anything not yet reached, and drop the flag unless a newer
        // sequence has taken over (it owns `active` now).
        const done = () => {
            reach(texts.length - 1)
            if (seqRef.current === seq) setActive(false)
        }
        setActive(true)
        if (engine === "browser") speakBrowser(segments, reach, done)
        else speakOpenAI(segments, reach, done, seq)
    }, [engine, speakOpenAI, speakBrowser]);

    // The one-text form every other caller uses: a one-segment sequence whose start is onReady.
    // onReady fires the moment audio ACTUALLY starts (or, on any failure, right away), so the caller can
    // reveal the interviewer's text in sync with the voice instead of 1-2s before the sound.
    const speak = useCallback((text: string, onReady?: () => void): void => {
        speakSequence([text], () => onReady?.())
    }, [speakSequence]);

    return { speak, speakSequence, speaking: active };
}

/**
 * Subscribe to the browser's voice list. getVoices() is populated ASYNCHRONOUSLY: on first paint
 * it's often [], then the browser fires `voiceschanged` once the list is ready. This hook reads it
 * eagerly AND on that event, so a voice picker re-renders when the real voices arrive.
 */
export function useVoices(): SpeechSynthesisVoice[] {
    const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
    useEffect(() => {
        if (!("speechSynthesis" in window)) return;
        const load = () => setVoices(window.speechSynthesis.getVoices());
        load(); // some browsers already have them synchronously
        window.speechSynthesis.addEventListener("voiceschanged", load); // others fire later
        return () => window.speechSynthesis.removeEventListener("voiceschanged", load);
    }, []);
    return voices;
}

/**
 * Pick the best-sounding English voice from the list, or null if none look good (caller then
 * falls back to the OS default). Heuristic, best-first: prefer voices whose name advertises a
 * neural engine ("Natural" on Windows, "Google" on Chrome), restricted to English locales.
 */
export function pickPreferredVoice(voices: SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
    const english = voices.filter((v) => v.lang.toLowerCase().startsWith("en"));
    const neural = english.find((v) => /natural|neural|google/i.test(v.name));
    return neural ?? english[0] ?? null;
}

// ============================ STT — the INPUT adapter ============================
// SpeechRecognition is NON-standard, so it's not in TypeScript's DOM lib. We read the
// constructor off `window` (webkit-prefixed on Chrome) and treat instances as `any` — the
// pragmatic cost of a browser API the type system doesn't know about.
function getRecognitionCtor(): any {
    const w = window as any;
    return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

/**
 * Turn speech into text, ACCUMULATED across pauses so multi-sentence answers survive.
 * Calls `onResult(text)` with the full running transcript (wire it to setDraft). Returns
 * { supported, listening, start, stop } to drive a mic button.
 *
 * This solves two things the naive single-utterance version didn't:
 *
 *   1. ACCUMULATION — with `continuous = true` the browser fires `onresult` repeatedly as
 *      you talk. `event.results` accumulates WITHIN a session, but a session can restart
 *      (see #2), so we keep `committedRef` = finalized text that survives restarts, and
 *      rebuild the whole string each event = committed + this session's final + the
 *      in-progress ("interim") guess.
 *
 *   2. PAUSE HANDLING — the Web Speech API exposes NO silence-threshold setting. Even with
 *      `continuous = true`, Chrome auto-fires `onend` after a stretch of silence, which
 *      would cut a mid-answer thinking pause off as "done". So when `onend` fires and the
 *      user did NOT press Stop, we immediately restart. Endpointing is therefore MANUAL:
 *      the recording ends only when the user clicks Stop (`stoppedByUserRef`). Nothing
 *      auto-decides "done" — that's the deliberate tradeoff of option 1.
 */
export function useSpeechRecognition(onResult: (text: string) => void) {
    const [listening, setListening] = useState(false);
    const recognitionRef = useRef<any>(null);
    const committedRef = useRef(""); // finalized text across ALL (re)starts of a recording
    const sessionFinalRef = useRef(""); // finalized text within the CURRENT session
    const stoppedByUserRef = useRef(false); // did the user click Stop (vs. a silence auto-end)?
    const supported = getRecognitionCtor() !== null;

    // Start ONE recognition session. onend calls this again to defeat the silence timeout.
    function beginSession(): void {
        const recognition = new (getRecognitionCtor())();
        recognition.lang = "en-US";
        recognition.continuous = true; // don't end at the first pause
        recognition.interimResults = true; // stream partial words for a live preview

        recognition.onresult = (event: any) => {
            // event.results accumulates within THIS session; split final vs. in-progress.
            let sessionFinal = "";
            let interim = "";
            for (let i = 0; i < event.results.length; i++) {
                const r = event.results[i];
                if (r.isFinal) sessionFinal += r[0].transcript;
                else interim += r[0].transcript;
            }
            sessionFinalRef.current = sessionFinal; // remembered so onend can commit it
            onResult((committedRef.current + sessionFinal + interim).trim());
        };

        recognition.onerror = (event: any) => {
            // "no-speech" is just silence — let onend auto-restart. A denied mic is fatal.
            if (event.error === "not-allowed" || event.error === "service-not-allowed") {
                stoppedByUserRef.current = true;
            }
        };

        recognition.onend = () => {
            // Bank this session's finalized text so a restart doesn't drop it.
            committedRef.current += sessionFinalRef.current;
            sessionFinalRef.current = "";
            if (stoppedByUserRef.current) {
                setListening(false); // user (or a fatal error) asked to stop -> done
            } else {
                beginSession(); // silence auto-ended us -> resume immediately
            }
        };

        recognitionRef.current = recognition;
        recognition.start();
    }

    function start(): void {
        if (!supported || listening) return;
        committedRef.current = "";
        sessionFinalRef.current = "";
        stoppedByUserRef.current = false;
        beginSession();
        setListening(true);
    }

    function stop(): void {
        stoppedByUserRef.current = true; // tell onend NOT to auto-restart
        recognitionRef.current?.stop();
        setListening(false);
    }

    return { supported, listening, start, stop };
}

// ============ Voice turn — record one spoken answer, transcribe it, hand it back ============
// Capture raw mic audio -> POST to /api/transcribe (Whisper) -> use the text. On top of that spine:
//   - it exposes the live `stream` in state so the page can watch it (useSpeaking's pulsing mic icon,
//     useNoInputPrompt's "check your mic"),
//   - "stop" means STOP + TRANSCRIBE + SUBMIT in one go (onFinalTranscript), so the UI drops the
//     separate "Send answer" click for the spoken path.
// The candidate always ends the turn: tap to start, tap to stop. Nothing auto-decides they're done.
export function useVoiceTurn(opts: {
    onFinalTranscript: (text: string) => void; // the page passes handleSend — the COMBINED stop+send
    deviceId?: string | null; // chosen mic; null/undefined = system default (see audioConstraints)
    // Fires the instant the recorder stops — i.e. the moment the candidate's answer ENDS, BEFORE
    // transcription starts. Lets the page raise its single "interviewer is preparing" flag at the true
    // start of the flow, spanning transcription too.
    onCaptureStopped?: () => void;
}) {
    const { onFinalTranscript, deviceId, onCaptureStopped } = opts;
    const [transcribe, { isLoading: transcribing }] = useTranscribeMutation();

    const [listening, setListening] = useState(false);
    // The live mic stream while recording, exposed so a consumer (useSpeaking) can watch the input
    // level — e.g. to pulse the candidate's mic icon when actual sound comes in. null whenever we're
    // not recording; the recorder still owns capture, this is just a read-only handle.
    const [stream, setStream] = useState<MediaStream | null>(null);

    const recorderRef = useRef<MediaRecorder | null>(null);
    const chunksRef = useRef<Blob[]>([]);

    // onFinalTranscript is a fresh closure each render (it captures draft/interviewId on the page). Ref
    // it so `start` below doesn't need it in its dep list and never goes stale.
    const onFinalRef = useRef(onFinalTranscript);
    onFinalRef.current = onFinalTranscript;
    // Same treatment for onCaptureStopped, so `start`'s recorder.onstop closure always calls the latest.
    const onCaptureStoppedRef = useRef(onCaptureStopped);
    onCaptureStoppedRef.current = onCaptureStopped;

    // Broad-support guard: getUserMedia + MediaRecorder (both need a secure context: https or localhost).
    const supported =
        typeof navigator !== "undefined" &&
        !!navigator.mediaDevices?.getUserMedia &&
        typeof MediaRecorder !== "undefined";

    // Open the mic + MediaRecorder on the CURRENT deviceId and wire its stop -> transcribe -> submit
    // tail. Extracted from start() so restartCapture (mic swapped mid-turn) can re-open WITHOUT
    // re-tripping the `listening` guard. Throws on a getUserMedia failure so the caller resets the button.
    // On stop it routes the final text to onFinalRef (submit), NOT setDraft — the combined stop+send.
    const beginCapture = useCallback(async () => {
        // Pin the user-chosen mic (or system default). `exact` fails loudly if it's gone rather
        // than silently recording the wrong device — the silent-capture bug we debugged.
        const s = await navigator.mediaDevices.getUserMedia({ audio: audioConstraints(deviceId) });
        setStream(s); // publish the live stream for level-metering; cleared in onstop below
        chunksRef.current = [];
        // Cross-browser container pick (Chrome->webm, Firefox->ogg, Safari->mp4); see helpers.ts.
        const { mimeType } = pickRecordingType();
        const recorder = new MediaRecorder(s, mimeType ? { mimeType } : undefined);
        recorder.ondataavailable = (e) => { if (e.data.size > 0) chunksRef.current.push(e.data); };
        recorder.onstop = async () => {
            s.getTracks().forEach((t) => t.stop()); // release the mic (the browser "recording" dot)
            // Clear the stream ONLY if a restart hasn't already swapped a fresh one in (guarding against a
            // late onstop nulling the new capture's stream); a normal stop always matches -> null.
            setStream((prev) => (prev === s ? null : prev));
            onCaptureStoppedRef.current?.(); // answer ENDED, transcription about to begin -> flow start
            try {
                // recorder.mimeType is the source of truth; filename extension must match it (else
                // Whisper mis-decodes -> "you" hallucination). See helpers.ts.
                const type = recorder.mimeType || mimeType || "audio/webm";
                const blob = new Blob(chunksRef.current, { type });
                const form = new FormData();
                form.append("audio", blob, filenameFor(type));
                const data = await transcribe(form).unwrap();
                onFinalRef.current((data.text ?? "").trim());
            } catch (e) {
                console.error("Failed to transcribe...", e);
                onFinalRef.current(""); // failed -> hand back empty so the consumer releases its flow flag
            }
            // ALWAYS hand the result back (even ""). The consumer guards empty (a pure-silence misfire
            // must not POST) AND uses the call to end its "preparing" flag; swallowing empty here would
            // strand that flag on. Keeping the no-empty-POST rule is the consumer's job now, not ours.
        };
        recorderRef.current = recorder;
        recorder.start();
    }, [deviceId, transcribe]);

    const start = useCallback(async () => {
        if (!supported || listening) return;
        try {
            await beginCapture();
            setListening(true);
        } catch {
            setListening(false); // denied mic / no device -> button resets to "Record"
        }
    }, [supported, listening, beginCapture]);

    // Swap the recording onto a newly-chosen mic mid-turn WITHOUT submitting what was captured so far —
    // the candidate is fixing a wrong/silent mic (the "check your mic" prompt sent them to Settings), so
    // the audio up to now is unusable. A MediaRecorder is bound to the stream it opened with, so a mic
    // change is otherwise ignored until the next turn. We DETACH the old recorder's onstop (its
    // transcribe+submit tail) and release its mic by hand, then re-open on the new device. `listening`
    // never drops, so the mic UI stays "recording" across the swap.
    const restartCapture = useCallback(async () => {
        const old = recorderRef.current;
        if (old && old.state !== "inactive") {
            old.onstop = null; // bypass transcribe+submit — this clip is pre-fix silence, throw it away
            old.stop();
            old.stream.getTracks().forEach((t) => t.stop()); // release the old mic (onstop normally does this)
        }
        try {
            await beginCapture();
        } catch {
            setListening(false); // the new device failed to open -> drop to idle
        }
    }, [beginCapture]);

    // Re-open capture when the mic device changes WHILE recording — only case: a swap made in Settings,
    // typically to fix a wrong mic the "check your mic" prompt flagged. The first render just records the
    // initial device; a change while idle is picked up by the next start() (beginCapture reads deviceId).
    const prevDeviceRef = useRef(deviceId);
    useEffect(() => {
        const changed = prevDeviceRef.current !== deviceId;
        prevDeviceRef.current = deviceId;
        if (changed && listening) restartCapture();
    }, [deviceId, listening, restartCapture]);

    // stop = end the turn NOW: fires recorder.onstop -> transcribe -> submit. Called by the "stop" tap
    // and by a timed interview running out of time.
    const stop = useCallback(() => {
        recorderRef.current?.stop();
        setListening(false);
    }, []);

    // cancel = abandon the in-progress recording WITHOUT transcribing or submitting. This is the "pause
    // the mic" the candidate wants when switching from voice to text mid-recording: stop() would fire the
    // transcribe+submit tail (posting a half-answer while they're typing), so instead we DETACH that tail
    // — the same onstop-nulling trick restartCapture uses to throw away pre-fix audio — and end at idle.
    // Switching back to voice waits for the next tap, like every other turn.
    const cancel = useCallback(() => {
        const rec = recorderRef.current;
        if (rec && rec.state !== "inactive") {
            rec.onstop = null; // bypass transcribe+submit — this audio is discarded, not sent
            rec.stop();
            rec.stream.getTracks().forEach((t) => t.stop()); // release the mic (onstop normally does this)
        }
        recorderRef.current = null;
        setStream(null); // no live stream to meter while paused
        setListening(false);
    }, []);

    return { supported, listening, transcribing, stream, start, stop, cancel };
}
