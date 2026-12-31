/**
 * Interview session — Nocturne mocks 2a (voice) and 2b (text), NOW WIRED. ONE route, two
 * modes, switchable mid-session. Full-viewport height.
 *
 * This is the home of the interview loop (originally prototyped in the now-removed App.tsx
 * skeleton). The voice logic (useVoiceTurn + useSpeak) and the RTK Query mutations
 * (submitAnswer / getScorecard) moved here verbatim; the design's
 * mock content is replaced by the real transcript/draft/voice state. What is NOT here is the
 * KICKOFF: /api/interview is fired by the producer (the job interview card on Dashboard / Jobs, or
 * Questions' practice card), which then navigates here with the fresh interview in route state.
 *
 * ACCESS IS GUARDED BY SessionLayout (the parent layout route): by the time this renders, a valid
 * interview is guaranteed and arrives via useSessionNav() — no missing-interview case to defend
 * against here. See SessionLayout.tsx for guard #1 (no interview -> redirect).
 *
 * GUARD #2 — NO RE-ENTERING A FINISHED SESSION — lives here: ending the interview grades it and
 * navigates to the detail view with { replace: true }, dropping /session out of history so the back
 * button can't return to it. The backend is the real gate (it 409s an answer to a finished
 * interview); this is the client-side half so the dead screen is never shown at all.
 *
 * NO QUESTION COUNTER, deliberately: an interview has no fixed length — the interviewer may probe
 * with follow-ups (or not) depending on the answer, so "question N of M" isn't knowable ahead of
 * time. The right rail lists the turns actually asked so far.
 *
 * A TIMED interview (a limit picked at kickoff) shows its time left in the header; an untimed one shows
 * no clock. The clock runs only on the candidate's turn (see useTurnCountdown). When it runs out, the
 * answer in progress is sent as the final one (POST /final-answer, no interviewer reply) and the
 * interview is graded on what was submitted (handleTimeUp).
 */
import { lazy, Suspense, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router";
import LoadingDots from "../components/LoadingDots";
import SettingsModal from "../components/SettingsModal";
import CodingPanel from "../components/CodingPanel";
import SessionHeader from "../components/session/SessionHeader";
import VoiceColumn from "../components/session/VoiceColumn";
import TextColumn from "../components/session/TextColumn";
import RightRail from "../components/session/RightRail";
import {
    useGetScorecardMutation,
    useLazyGetResumeQuery,
    useSubmitAnswerMutation,
    useSubmitFinalAnswerMutation,
    useSubmitVoiceAnswerMutation,
    useTranscribeMutation,
    type AnswerResponse,
    type DiagramDoc,
    type PlanQuestion,
    type TurnFields,
    type VoiceAnswerResponse,
} from "../api";
import { useSessionNav } from "./SessionLayout";
import {
    cueProblem,
    diagramsEqual,
    diagramSignature,
    emptyDiagram,
    hasOwnCode,
    heardTextFromError,
    interviewTitle,
    loadStoredCodeLanguage,
    saveStoredCodeLanguage,
    sentCodeByLanguage,
    splitReply,
    starterCode,
    withCodeFence,
} from "../helpers";
import { CODING_PROBLEM_CUE, DIAGRAM_ONLY_ANSWER, type CodeLanguage, type TranscriptLine } from "../constants";
import { useInterviewSettings, useMicOptions, useNoInputPrompt, useSpeaking, useTurnCountdown } from "../hooks";
import { useToast } from "../toast/ToastProvider";
import { pickPreferredVoice, setVoicePrefs, useSpeak, useVoices, useVoiceTurn } from "../voice/speech";

// The system-design canvas, lazy so React Flow (and its CSS) only download when a system-design
// question comes up. Every other interview never pays for it.
const DiagramPanel = lazy(() => import("../components/diagram/DiagramPanel"));

/* ══════════════════════════════════════════════════════════════════════════
   The running interview — all the state + loop lives here. A valid interview is
   guaranteed by SessionLayout and read via useSessionNav().
   ══════════════════════════════════════════════════════════════════════ */
export default function SessionPage() {
    const navigate = useNavigate();
    const nav = useSessionNav();

    // interviewId is a stable guard param (it never changes for this mounted session), so we read it
    // once off nav rather than threading nav.interviewId through every handler.
    const interviewId = nav.interviewId;

    // The candidate's interview settings — answer mode, TTS engine and mic — seeded from localStorage
    // (what they picked on the Interview settings page or last session) and written back on change.
    const { mode, setMode, ttsEngine, setTtsEngine, micDeviceId, setMicDeviceId } = useInterviewSettings();
    const [transcript, setTranscript] = useState<TranscriptLine[]>([]);
    const [draft, setDraft] = useState("");
    // done = the client-driven loop exhausted the bank (submitAnswer told us). ended = we've kicked
    // off grading + navigation away, used to freeze the UI so nothing double-fires.
    const [done, setDone] = useState(false);
    const [ended, setEnded] = useState(false);

    // THE ONE "interviewer is preparing the next turn" flag. It owns the WHOLE pipeline as a single
    // span — set true at the start of a turn (the candidate finishing their answer, or the initial
    // seed) and cleared exactly once when the next question is revealed (revealLine, from speak()'s
    // onReady = the moment its TTS begins and the text shows). This deliberately REPLACES OR-ing
    // transcribing/answering/pending together for the "thinking" indicator: those flags flip at
    // different instants, leaving one-render gaps where all read false and the previous question
    // flashed. A single latch set-at-start / cleared-at-reveal has no such gap by construction.
    const [preparing, setPreparing] = useState(false);

    // TIMED INTERVIEW — the limit (null = untimed: no clock) and the time the server says was already
    // used. A fresh start gets the limit from the producer (used = 0); a resume sets both from its
    // payload. `timeUp` freezes the controls once the clock runs out; the ref mirrors it for handleSend,
    // which the voice hook calls from an older render's closure.
    const [timeLimitMs, setTimeLimitMs] = useState<number | null>(
        nav.timeLimitSeconds ? nav.timeLimitSeconds * 1000 : null,
    );
    const [timeUsedMs, setTimeUsedMs] = useState(0);
    const [timeUp, setTimeUp] = useState(false);
    const timeUpRef = useRef(false);
    const { toast } = useToast();

    // CODING QUESTIONS — the coding panel beside the conversation, while the question on the table has
    // one (its TYPE decides, like the diagram canvas, so a Practice interview with a coding question in
    // it shows the editor for that question only). A fresh start knows from the first question; a resume
    // and each advance learn it from their payloads. `problem` is the PLAN question on the table (never a
    // probe), swapped when a turn advances. `code` rides along with the next answer whenever it differs
    // from `lastSentCode`, so an unchanged editor isn't re-sent (and re-read) every turn.
    // A bank coding problem opens on its STARTER CODE (`problem.starter_code`, LeetCode's signature with an empty
    // body, per language), so Java and C++ signatures match what runs the code. A starter is only ever put in an
    // editor the candidate hasn't typed in: a new problem, or a language not written in yet on this one.
    const [hasCodeEditor, setHasCodeEditor] = useState(nav.question?.has_code_editor ?? false);
    const [problem, setProblem] = useState<PlanQuestion | null>(nav.question ?? null);
    const [language, setLanguage] = useState<CodeLanguage>(loadStoredCodeLanguage);
    const [code, setCode] = useState(() => starterCode(nav.question, language));
    const [lastSentCode, setLastSentCode] = useState("");
    // What was written in the OTHER languages for this problem: switching languages parks the editor's
    // contents under the old one and opens the new one with what was written in it before (or its starter code,
    // the first time). `code` is always the current language's draft. Cleared along with `code` on a new problem.
    const [codeDrafts, setCodeDrafts] = useState<Partial<Record<CodeLanguage, string>>>({});
    function handleChangeLanguage(next: CodeLanguage) {
        if (next === language) return;
        setCodeDrafts((drafts) => ({ ...drafts, [language]: code }));
        setCode(codeDrafts[next] ?? starterCode(problem, next));
        setLanguage(next);
        saveStoredCodeLanguage(next); // the next coding round opens in it too
    }
    // an untouched starter isn't the candidate's code, so it never goes with an answer
    const codeChanged = hasCodeEditor && hasOwnCode(code, problem, language) && code !== lastSentCode;

    // SYSTEM-DESIGN CANVAS: the diagram panel beside the conversation, while the question on the
    // table has one (its TYPE decides, so a mixed Practice interview shows it per question). A fresh
    // start knows from the first question; a resume and each advance learn it from their payloads.
    // `diagram` is the canvas as DiagramDoc; `lastSentDiagram` is the last one sent for this question.
    // Two different "changed" tests, because the server 400s a text-less turn that only moved nodes:
    //   diagramChanged        - anything, layout included: the diagram rides along (positions persist).
    //   diagramContentChanged - the design itself: only this makes a diagram-only send possible.
    const [hasDiagramCanvas, setHasDiagramCanvas] = useState(nav.question?.has_diagram_canvas ?? false);
    const [diagram, setDiagram] = useState<DiagramDoc>(emptyDiagram);
    const [lastSentDiagram, setLastSentDiagram] = useState<DiagramDoc>(emptyDiagram);
    const diagramChanged = hasDiagramCanvas && !diagramsEqual(diagram, lastSentDiagram);
    const diagramContentChanged = hasDiagramCanvas && diagramSignature(diagram) !== diagramSignature(lastSentDiagram);
    // Either workspace replaces the right rail with a panel beside a narrower conversation.
    const hasSidePanel = hasCodeEditor || hasDiagramCanvas;

    // The RTK Query mutations the in-session loop needs. startInterview already ran on the producer;
    // the scorecard is fetched once, on end. A spoken turn goes to submitVoiceAnswer (transcribe +
    // answer in one request); transcribe alone is only for a timed interview's last recording.
    const [submitAnswer, { isLoading: answeringTyped }] = useSubmitAnswerMutation();
    const [submitVoiceAnswer, { isLoading: answeringVoice }] = useSubmitVoiceAnswerMutation();
    const [transcribe] = useTranscribeMutation();
    // Only gates text mode's Send button (the "thinking" indicator is the `preparing` flow flag).
    const answering = answeringTyped || answeringVoice;
    const [getScorecard, { isLoading: scoring }] = useGetScorecardMutation();
    const [submitFinalAnswer] = useSubmitFinalAnswerMutation();
    // Resume — lazy so it fires only when entering in resume mode (see the seed effect below),
    // not on every mount. The backend 409s unless this is the most recent unfinished interview.
    const [triggerResume] = useLazyGetResumeQuery();

    // Which TTS engine speaks the interviewer's turns. "neural" = natural (spends tokens),
    // "browser" = free/robotic (handy for debugging without burning credit). useSpeak(engine)
    // dispatches; the Settings modal flips it, mid-session is fine.
    const { speak, speakSequence, speaking } = useSpeak(ttsEngine);

    // Which microphone to capture from (micDeviceId, from useInterviewSettings above). "" = system
    // default; a real deviceId pins that exact mic — the picker exists because a wrong default mic
    // silently recorded nothing on Firefox. Threaded into useVoiceTurn so the recorder opens that
    // device. Seeded from localStorage, so it takes effect from turn one.
    const { micOptions, refresh: refreshMics } = useMicOptions();

    // The in-session Settings modal (behind the header gear): mic + live test meter, TTS engine, and
    // the voice/text mode toggle. Open state only — the settings themselves live in the state above.
    const [settingsOpen, setSettingsOpen] = useState(false);

    // Voice answers: tap to start, tap to stop. onRecorded is the COMBINED stop+send: the hook hands us
    // the recording and handleRecorded sends it (transcribed and answered in one request).
    const { supported, listening, stream, start, stop, cancel } =
        useVoiceTurn({
            deviceId: micDeviceId || null,
            onRecorded: (audio, filename) => handleRecorded(audio, filename),
            // Answer ended (mic stopped) -> raise the flag NOW, before the recording is sent, so the "…"
            // holds through the whole voice pipeline. runTurn releases it (silent recording) or the
            // reveal does.
            onCaptureStopped: () => setPreparing(true),
        });

    // Is the candidate actually making sound right now? hark watches the live mic stream (null when
    // not recording -> false). Drives the "You" cell's pulsing mic icon — the real "you're speaking"
    // signal, unlike `listening` which is just "the mic is armed". See useSpeaking.
    const userSpeaking = useSpeaking(stream);

    // The "check your mic" watch: the mic is armed but NO sound is coming through it (a wrong/dead mic,
    // or the candidate never started). It fires only when nothing was ever heard, and never ends the
    // turn. It disarms the instant any sound registers (userSpeaking), so a thinking pause never trips
    // it and, once the candidate has spoken, it stays quiet for the rest of the recording. See
    // useNoInputPrompt. `dismissNoInput` hides it when they head to Settings via the prompt's button.
    const { noInput, dismiss: dismissNoInput } = useNoInputPrompt(listening, userSpeaking);
    // The prompt's action: clear it and open Settings (mic picker + live test meter) so they can fix the
    // input. Changing the mic there re-opens capture on the new device mid-turn (see useVoiceTurn).
    function handleCheckMic() {
        dismissNoInput();
        setSettingsOpen(true);
    }

    // Device labels are blank until mic permission is granted; the first recording grants it, so
    // re-enumerate when a stream opens to swap the generic "Microphone N" for real device names.
    useEffect(() => {
        if (stream) refreshMics();
    }, [stream, refreshMics]);

    // Browser-voice auto-pick (only matters for the "browser" engine, harmless otherwise): grab the
    // best system voice the moment the async list loads and push it into speak()'s shared prefs.
    const voices = useVoices();
    const [selectedVoiceURI, setSelectedVoiceURI] = useState<string | null>(null);
    useEffect(() => {
        if (selectedVoiceURI !== null || voices.length === 0) return;
        const preferred = pickPreferredVoice(voices);
        if (preferred) {
            setSelectedVoiceURI(preferred.voiceURI);
            setVoicePrefs({ voiceURI: preferred.voiceURI });
        }
    }, [voices, selectedVoiceURI]);

    // Stable per-line id (a ref counter, not state — it never renders). Lets revealLine() target the
    // exact "thinking…" bubble by id even if the user sends again before its audio starts.
    const lineIdRef = useRef(0);
    function nextId() {
        lineIdRef.current += 1;
        return lineIdRef.current;
    }
    // Swap a pending interviewer bubble's placeholder for the real text — called from speak()'s
    // onReady, i.e. exactly when audio begins. Matches by id so it hits the right bubble. This is also
    // the SINGLE place `preparing` is cleared on the happy path: the interviewer's turn is now on
    // screen and audible, so the flow is over.
    // `prompt` is what voice mode headlines; `remark` marks it as the interviewer's remark, which
    // showQuestion swaps for the question once the voice reaches it.
    function revealLine(id: number, text: string, prompt?: string, remark = false) {
        setTranscript((t) => t.map((l) => (l.id === id ? { ...l, text, prompt, remark, pending: false } : l)));
        setPreparing(false);
    }
    // A spoken answer's words arrived (with the reply, or with a failure after transcription): fill the
    // candidate's pending line.
    function fillAnswerLine(id: number, text: string) {
        setTranscript((t) => t.map((l) => (l.id === id ? { ...l, text, pending: false } : l)));
    }
    // The question's clip just started: switch that line's headline from the remark to the question.
    function showQuestion(id: number, prompt: string | undefined) {
        setTranscript((t) => t.map((l) => (l.id === id ? { ...l, prompt, remark: false } : l)));
    }

    // Seed the session ONCE. Two entry paths (see SessionNavState): a FRESH start seeds the first
    // question from the producer's firstMessage; a RESUME rebuilds the transcript from the server and
    // continues on the question that was on the table. A ref guards StrictMode's double-invoke in dev.
    const seededRef = useRef(false);
    useEffect(() => {
        if (seededRef.current) return;
        seededRef.current = true;

        // ── RESUME: redraw an in-progress interview from GET /api/interviews/{id}/resume ──────────
        if (nav.resume) {
            (async () => {
                let payload;
                try {
                    payload = await triggerResume(interviewId).unwrap();
                } catch (e) {
                    // 409 (no longer the most recent unfinished) / 403 / 404 — not resumable. Drop
                    // back to the dashboard rather than show an empty or wrong session.
                    console.error(e);
                    navigate("/", { replace: true });
                    return;
                }
                // Rebuild the visible transcript from the COMPLETED exchanges, oldest-first: each is an
                // interviewer prompt + your answer. Fresh line ids keep later reveals race-safe. (The
                // model's own memory — reactions, clarifications — is already in message_history on the
                // server; this is just the human transcript, same as the History detail view.)
                // A coding round resumes into the panel: the problem on the table, and the editor seeded
                // with the code sent for it — each language's latest as its draft, opening in the language
                // last sent (marked as sent, so it isn't re-sent unchanged).
                // A timed interview continues the server's clock (used up already = straight to grading).
                if (payload.time_limit_seconds) {
                    setTimeLimitMs(payload.time_limit_seconds * 1000);
                    setTimeUsedMs(payload.time_used_ms);
                }
                const coding = payload.question?.has_code_editor ?? false;
                const problemText = payload.question?.text;
                const shown = (text: string) => (coding ? cueProblem(text, problemText, CODING_PROBLEM_CUE) : text);
                setProblem(payload.question);
                // A system-design question resumes into the canvas, seeded with its latest diagram
                // (marked as sent, so it isn't re-sent unchanged).
                if (payload.question?.has_diagram_canvas) {
                    setHasDiagramCanvas(true);
                    if (payload.diagram) {
                        setDiagram(payload.diagram);
                        setLastSentDiagram(payload.diagram);
                    }
                }
                if (coding) {
                    setHasCodeEditor(true);
                    const sent = sentCodeByLanguage(
                        payload.turns.filter((t) => t.question_id === payload.question?.slug).map((t) => t.answer),
                    );
                    if (sent.last) {
                        setCodeDrafts(sent.byLanguage);
                        setLanguage(sent.last.language);
                        setCode(sent.last.code);
                        setLastSentCode(sent.last.code);
                    } else {
                        // nothing sent for it yet: the problem's starter code, as on a fresh start
                        setCode(starterCode(payload.question, language));
                    }
                }
                const lines: TranscriptLine[] = [];
                for (const turn of payload.turns) {
                    lines.push({ id: nextId(), who: "interviewer", text: shown(turn.question_text) });
                    lines.push({ id: nextId(), who: "you", text: turn.answer, diagramUpdated: turn.diagram_updated });
                }
                // The open turn — the question awaiting an answer — is the current interviewer line.
                // A not-done interview always has one; guard anyway. Speak it (text is already on
                // screen, so no reveal callback) so a voice user can just answer.
                if (payload.current_question) {
                    const current = shown(payload.current_question);
                    lines.push({ id: nextId(), who: "interviewer", text: current });
                    setTranscript(lines);
                    speak(current);
                } else {
                    setTranscript(lines);
                }
            })();
            return;
        }

        // ── FRESH START: seed the first question from firstMessage and speak it ───────────────────
        // A "thinking…" bubble now, revealed the instant the voice is ready. (Autoplay may be blocked
        // because the click that allowed it happened before the route change; if so onReady still
        // fires immediately and the text just reveals without sound — same graceful path as a synth
        // failure.)
        // A coding problem isn't read aloud — the interviewer points at the panel instead.
        const first = hasCodeEditor
            ? cueProblem(nav.firstMessage ?? "", nav.question?.text, CODING_PROBLEM_CUE)
            : (nav.firstMessage ?? "");
        const id = nextId();
        setPreparing(true); // hold "…" until the first question's TTS is ready (revealLine clears it)
        setTranscript([{ id, who: "interviewer", text: "", pending: true }]);
        speak(first, () => revealLine(id, first));
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    // In a coding round the editor's contents ride along with a turn (typed or spoken) when they've
    // changed since the last send — and code alone is a valid turn ("here's my solution").
    // A system-design canvas works the same way: the diagram rides along on any change (layout
    // included), and a diagram alone is a valid turn, but only if the DESIGN changed (see
    // diagramContentChanged): a text-less turn that only moved nodes has nothing to say.
    function turnFields(sentCode: string | undefined, sentDiagram: DiagramDoc | undefined): TurnFields {
        return {
            ...(sentCode ? { code: sentCode, language } : {}),
            ...(sentDiagram ? { diagram: sentDiagram } : {}),
            ...(timeLimitMs !== null ? { turn_ms: takeTurnMs() } : {}),
        };
    }

    // send a TYPED answer (POST /api/answer) — one iteration of the loop.
    async function handleSend() {
        const text = draft.trim();
        const sentCode = codeChanged ? code : undefined;
        const sentDiagram = diagramChanged ? diagram : undefined;
        // Time ran out: this is the FINAL answer (the draft / code / diagram handleTimeUp sent),
        // recorded with no interviewer reply, then graded.
        if (timeUpRef.current) {
            await handleFinalAnswer(text, sentCode, sentDiagram);
            return;
        }
        // Nothing to send, or a terminal state: bail without POSTing.
        if (!interviewId || (!text && !sentCode && !diagramContentChanged) || done || ended) return;
        setDraft("");
        await runTurn(text, sentCode, sentDiagram, async () => ({
            text,
            reply: await submitAnswer({ interview_id: interviewId, text, ...turnFields(sentCode, sentDiagram) }).unwrap(),
        }));
    }

    // send a SPOKEN answer — the voice hook's combined stop+send. Normally ONE request
    // (POST /api/answer/voice): the server transcribes and answers, and the candidate's words come
    // back with the reply.
    async function handleRecorded(audio: Blob, filename: string) {
        const sentCode = codeChanged ? code : undefined;
        const sentDiagram = diagramChanged ? diagram : undefined;
        // Time ran out mid-recording: transcribe only (POST /api/transcribe), then record it as the
        // FINAL answer with no interviewer reply. A failed transcription still grades the rest.
        if (timeUpRef.current) {
            let text = "";
            try {
                const form = new FormData();
                form.append("audio", audio, filename);
                text = (await transcribe(form).unwrap()).text.trim();
            } catch (e) {
                console.error("Failed to transcribe...", e);
            }
            await handleFinalAnswer(text, sentCode, sentDiagram);
            return;
        }
        // A terminal state: release the flag onCaptureStopped raised so the "…" doesn't hang.
        if (!interviewId || done || ended) {
            setPreparing(false);
            return;
        }
        await runTurn(null, sentCode, sentDiagram, () =>
            submitVoiceAnswer({
                interview_id: interviewId,
                audio,
                filename,
                fields: turnFields(sentCode, sentDiagram),
            }).unwrap(),
        );
    }

    // One interviewer turn, typed or spoken: show the candidate's line, send, then speak the reply.
    // `shownText` is the answer when the page already has it (typed); null for a recording, whose
    // words only arrive with the response. `request` returns the /answer/voice shape for both.
    async function runTurn(
        shownText: string | null,
        sentCode: string | undefined,
        sentDiagram: DiagramDoc | undefined,
        request: () => Promise<VoiceAnswerResponse>,
    ) {
        setPreparing(true); // typed-answer path starts the flow here (voice already raised it on capture-stop)
        // 1. Append the answer AND the interviewer's pending "thinking…" bubble in ONE update, UP FRONT
        //    (not after the request resolves). Keeping the pending line present for the whole request
        //    means there's never a render where the request has finished but the pending line isn't
        //    there yet — that gap briefly unhid the PREVIOUS question ("flash → back to thinking → real
        //    question"). A recording's line starts pending too and is filled when its words arrive.
        //    The "you" line shows the same text + fence the server stores for the turn (and the same
        //    marker for a diagram-only turn), tagged when it changed the design.
        const youId = nextId();
        const pendingId = nextId();
        const diagramUpdated = diagramContentChanged;
        const answerText = (text: string) => withCodeFence(text, sentCode, language) || DIAGRAM_ONLY_ANSWER;
        const youLine: TranscriptLine =
            shownText === null
                ? { id: youId, who: "you", text: "", pending: true, diagramUpdated }
                : { id: youId, who: "you", text: answerText(shownText), diagramUpdated };
        setTranscript((t) => [...t, youLine, { id: pendingId, who: "interviewer", text: "", pending: true }]);
        // 2. The code and diagram count as sent; put them back if the turn doesn't record them.
        const previousSentCode = lastSentCode;
        if (sentCode) setLastSentCode(sentCode);
        const previousSentDiagram = lastSentDiagram;
        if (sentDiagram) setLastSentDiagram(sentDiagram);
        function unsend() {
            setLastSentCode(previousSentCode);
            setLastSentDiagram(previousSentDiagram);
        }
        // 3. Send.
        let res: VoiceAnswerResponse;
        try {
            res = await request();
        } catch (e) {
            // Surface the failure IN the pending bubble — don't leave it "thinking" forever, and don't
            // add a second interviewer line. (A 409 here would mean the interview finished under us —
            // rare, since we gate on `done`, but honest to show.) The code and diagram weren't
            // recorded, so they count as unsent again and go with the retry. A recording that was
            // transcribed still shows what was heard; one that wasn't loses its empty line.
            console.error(e);
            unsend();
            if (shownText === null) {
                const heard = heardTextFromError(e);
                if (heard) fillAnswerLine(youId, answerText(heard));
                else setTranscript((t) => t.filter((l) => l.id !== youId));
            }
            revealLine(pendingId, "Sorry, I couldn't record that. Try again.");
            return;
        }
        // 4. A silent recording (nothing said, nothing else changed): no turn was taken, so both lines
        //    come back down and the mic unlocks.
        if (res.reply === null) {
            unsend();
            setTranscript((t) => t.filter((l) => l.id !== youId && l.id !== pendingId));
            setPreparing(false);
            return;
        }
        if (shownText === null) fillAnswerLine(youId, answerText(res.text));
        handleReply(res.reply, pendingId);
    }

    // The interviewer's reply to a recorded turn: follow the workspace to a new question, then speak it.
    function handleReply(res: AnswerResponse, pendingId: number) {
        // Advanced to the next plan question. The workspace follows ITS type flags, not the previous
        // question's: a coding question opens the editor fresh on the new problem, a system-design one a
        // blank canvas, and either hides when the next question in a mixed Practice interview doesn't
        // have it. The DiagramPanel is keyed by the question, so the new problem remounts it from the
        // blank `diagram`.
        let message = res.message;
        let prompt = res.prompt;
        if (res.question) {
            // a coding problem isn't read aloud: the interviewer points at the panel instead
            if (res.question.has_code_editor) {
                message = cueProblem(message, res.question.text, CODING_PROBLEM_CUE);
                if (prompt) prompt = cueProblem(prompt, res.question.text, CODING_PROBLEM_CUE);
            }
            if (res.question.slug !== problem?.slug) {
                setProblem(res.question);
                setHasDiagramCanvas(res.question.has_diagram_canvas);
                setHasCodeEditor(res.question.has_code_editor);
                setDiagram(emptyDiagram());
                setLastSentDiagram(emptyDiagram());
                // every language starts over on the new problem: its starter code, or blank without one
                setCode(starterCode(res.question, language));
                setCodeDrafts({});
                setLastSentCode("");
            }
        }
        // Speak the reply as clips (remark, then question) and follow the voice:
        //   1. the remark's clip starts -> reveal the full reply in the rail; the headline shows the remark
        //   2. the question's clip starts -> the headline switches to the question
        // A reply without a remark (clarification, answer request) is one clip headlining `prompt`.
        const segments = splitReply(message, res.reaction);
        const remark = segments.length > 1 ? segments[0] : undefined;
        speakSequence(segments, (index) => {
            if (index === 0) revealLine(pendingId, message, remark ?? prompt, remark !== undefined);
            else showQuestion(pendingId, prompt);
        });
        if (res.done) setDone(true);
    }

    // End the interview: grade what's recorded (POST /api/scorecard) then leave for the detail view.
    // `replace: true` is guard #2 — it drops /session from history so the finished session can't be
    // returned to. We navigate even if grading errors (the detail page can show it ungraded); `ended`
    // freezes the controls the moment this starts so a double-tap can't double-grade.
    async function handleEnd() {
        if (!interviewId || ended) return;
        setEnded(true);
        try {
            await getScorecard({ interview_id: interviewId }).unwrap();
        } catch (e) {
            console.error(e);
        }
        navigate(`/interviews/${interviewId}`, { replace: true });
    }

    // ── TIME'S UP ─────────────────────────────────────────────────────────────────────────────────
    // The countdown hit 0 (it only runs on the candidate's turn, so the interviewer is never mid-reply).
    // Whatever the candidate has in progress is still theirs to be graded on:
    //   1. freeze the controls (timeUp) and flag the final-answer path in handleSend and
    //      handleRecorded (timeUpRef)
    //   2. recording? stop it: the recording arrives through onRecorded -> handleRecorded, which
    //      transcribes it and sends it as the final answer
    //   3. otherwise handleSend() now: it sends the typed draft / changed code / changed diagram, or
    //      goes straight to grading when there's nothing (see handleFinalAnswer)
    function handleTimeUp() {
        if (!interviewId || done || ended) return;
        timeUpRef.current = true;
        setTimeUp(true);
        toast("The interview has ended, submitting your answers...", { variant: "info" });
        if (listening) {
            stop();
            return;
        }
        handleSend();
    }

    // The final answer of a timed-out interview: show it, record it (POST /final-answer: no LLM call, the
    // interview ends), then grade via handleEnd. Nothing in progress = straight to grading, since
    // /scorecard ignores the open turn. A failed record still grades what was already submitted.
    async function handleFinalAnswer(text: string, sentCode: string | undefined, sentDiagram: DiagramDoc | undefined) {
        if (!interviewId) return;
        if (text || sentCode || diagramContentChanged) {
            setTranscript((t) => [
                ...t,
                {
                    id: nextId(),
                    who: "you",
                    text: withCodeFence(text, sentCode, language) || DIAGRAM_ONLY_ANSWER,
                    diagramUpdated: diagramContentChanged,
                },
            ]);
            setDraft("");
            try {
                await submitFinalAnswer({
                    interview_id: interviewId,
                    text,
                    ...(sentCode ? { code: sentCode, language } : {}),
                    ...(sentDiagram ? { diagram: sentDiagram } : {}),
                    turn_ms: takeTurnMs(),
                }).unwrap();
            } catch (e) {
                console.error(e);
                toast("Couldn't record your last answer. Grading the rest.", { variant: "error" });
            }
        }
        await handleEnd();
    }

    // The countdown itself. `running` = the candidate's turn: the single flow flag (`preparing`, raised
    // at mic-stop or send) and TTS playback (`speaking`) pause it, so transcription, the LLM and the
    // interviewer's voice never cost time. Inert when untimed.
    const { remainingMs, takeTurnMs } = useTurnCountdown({
        limitMs: timeLimitMs,
        usedMs: timeUsedMs,
        running: timeLimitMs !== null && !preparing && !speaking && !done && !ended && !timeUp,
        onExpire: handleTimeUp,
    });

    // ── Pause the mic on voice->text ─────────────────────────────────────────────────────────────
    // Switching to text mid-recording abandons the recording via cancel(): stop WITHOUT transcribing or
    // submitting, so a half-spoken answer is discarded rather than posted while the candidate types.
    // Switching back to voice waits for a tap, like every turn. prevModeRef makes the body act on the
    // actual voice->text transition, not every state change that re-runs the effect.
    const prevModeRef = useRef(mode);
    useEffect(() => {
        const prev = prevModeRef.current;
        prevModeRef.current = mode;
        if (prev !== mode && mode === "text" && listening) cancel();
    }, [mode, listening, cancel]);

    // ── Derived view state ───────────────────────────────────────────────────────────────────────
    // Interviewer turns asked so far, oldest-first — drives the right-rail list and the current
    // question shown in voice mode. No count/total is derived from it (see the header note).
    const interviewerLines = useMemo(() => transcript.filter((l) => l.who === "interviewer"), [transcript]);
    const currentQuestion = interviewerLines[interviewerLines.length - 1];

    // Time's up freezes the controls exactly like ending does (the interview is on its way to grading).
    const frozen = ended || timeUp;

    return (
        <div className="flex h-screen flex-col bg-bg text-ink">
            <SessionHeader
                title={interviewTitle(nav).join(" · ")}
                mode={mode}
                ended={ended}
                remainingMs={remainingMs}
                clockPaused={preparing || speaking || frozen}
                onOpenSettings={() => setSettingsOpen(true)}
            />

            {/* ── Body: centre column + right rail — or, in a coding round or on a system-design question,
                the conversation beside the coding panel / diagram canvas (stacked on narrow screens, where
                the panel still has to be reachable) ── */}
            {/* minmax(0,1fr) rows pin the body to the viewport: a column that outgrows it (a long question,
                a long rail list) scrolls INSIDE itself instead of stretching the row and scrolling the page. */}
            <div
                className={
                    "grid min-h-0 flex-1 grid-cols-1 " +
                    (hasSidePanel
                        ? "grid-rows-[minmax(0,1fr)_minmax(0,1fr)] lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)] lg:grid-rows-[minmax(0,1fr)]"
                        : "grid-rows-[minmax(0,1fr)] lg:grid-cols-[1fr_300px]")
                }
            >
                {mode === "voice" ? (
                    <VoiceColumn
                        question={currentQuestion}
                        listening={listening}
                        userSpeaking={userSpeaking}
                        speaking={speaking}
                        // The single flow flag (mic-stop -> transcribe + answer -> the next question's
                        // TTS begins). Drives the "thinking" indicator AND locks the mic so no new
                        // recording starts mid-preparation. No OR of transcribing/answering -> no gap.
                        preparing={preparing}
                        supported={supported}
                        noInput={noInput}
                        done={done}
                        ended={frozen}
                        onToggleMic={() => (listening ? stop() : start())}
                        onCheckMic={handleCheckMic}
                        onSwitch={() => setMode("text")}
                        onEnd={handleEnd}
                    />
                ) : (
                    <TextColumn
                        transcript={transcript}
                        draft={draft}
                        setDraft={setDraft}
                        waiting={preparing}
                        answering={answering}
                        coding={hasCodeEditor}
                        // a turn can be code alone, or a changed design alone, so either enables Send
                        // with an empty draft (a layout-only move doesn't: the server would 400 it)
                        canSend={draft.trim() !== "" || codeChanged || diagramContentChanged}
                        done={done}
                        ended={frozen}
                        onSend={() => handleSend()}
                        onSwitch={() => setMode("voice")}
                        onEnd={handleEnd}
                    />
                )}

                {hasCodeEditor ? (
                    <CodingPanel
                        problem={problem}
                        code={code}
                        onChangeCode={setCode}
                        language={language}
                        onChangeLanguage={handleChangeLanguage}
                        mode={mode}
                        readOnly={done || frozen}
                    />
                ) : hasDiagramCanvas ? (
                    // Keyed by the question: a new one remounts the canvas from `diagram` (blank on an
                    // advance, the saved one on a resume). After mount the panel reports every change
                    // back through setDiagram.
                    <Suspense
                        fallback={
                            <div className="flex items-center justify-center border-t border-divider lg:border-l lg:border-t-0">
                                <LoadingDots />
                            </div>
                        }
                    >
                        <DiagramPanel
                            key={problem?.slug}
                            question={problem}
                            initialDiagram={diagram}
                            onChange={setDiagram}
                            mode={mode}
                            readOnly={done || frozen}
                        />
                    </Suspense>
                ) : (
                    <RightRail isResume={nav?.resume ?? false} mode={mode} interviewerLines={interviewerLines} scoring={scoring} />
                )}
            </div>

            {/* In-session settings (mic + live test meter, TTS engine, voice/text mode), behind the
                header gear. Changes persist via useInterviewSettings; onMicReady re-reads device labels
                once the test meter grants mic permission. */}
            <SettingsModal
                open={settingsOpen}
                onClose={() => setSettingsOpen(false)}
                mode={mode}
                onChangeMode={setMode}
                ttsEngine={ttsEngine}
                onChangeTtsEngine={setTtsEngine}
                micOptions={micOptions}
                micDeviceId={micDeviceId}
                onChangeMic={setMicDeviceId}
                onMicReady={refreshMics}
            />
        </div>
    );
}
