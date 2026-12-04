/**
 * Plays ONE clip of raw PCM audio while it's still downloading. No React, no network: useSpeak (speech.ts)
 * pushes the bytes /api/tts streams in, and awaits play().
 *
 * The format is what /api/tts sends: TTS_SAMPLE_RATE, 16-bit signed little-endian, mono, no header.
 */
import {
    TTS_AUTOPLAY_TIMEOUT_MS,
    TTS_PREBUFFER_SECONDS,
    TTS_SAMPLE_RATE,
    TTS_SCHEDULE_LEAD_SECONDS,
} from "../constants";

export interface PcmClip {
    /** Add bytes as they arrive. They're held until play(). */
    push: (bytes: Uint8Array) => void;
    /** No more bytes are coming, whether the download succeeded or failed. */
    finish: () => void;
    /**
     * Play the clip. onStart fires as its sound begins (never, if there's nothing to hear). The promise
     * ALWAYS resolves, however the clip ends, because the mic stays locked until it does.
     */
    play: (onStart: () => void) => Promise<void>;
    /** Silence the clip now. Its play() resolves. */
    stop: () => void;
}

// One AudioContext for every clip (browsers limit how many a page may open). Created on first use, at the
// audio's own rate: otherwise each piece is resampled separately, and the joins click.
let sharedContext: AudioContext | null = null;
function getContext(): AudioContext {
    sharedContext ??= new AudioContext({ sampleRate: TTS_SAMPLE_RATE });
    return sharedContext;
}

// Whether the context can make sound. When autoplay is blocked, resume() may stay pending forever instead
// of rejecting, hence the timeout.
async function ensureRunning(context: AudioContext): Promise<boolean> {
    if (context.state !== "running") {
        const timeout = new Promise<void>((resolve) => window.setTimeout(resolve, TTS_AUTOPLAY_TIMEOUT_MS));
        await Promise.race([context.resume().catch(console.error), timeout]);
    }
    return context.state === "running";
}

export function createPcmClip(): PcmClip {
    const context = getContext();
    let queue: Float32Array[] = []; // decoded, not scheduled yet
    let queuedSamples = 0;
    let carry: Uint8Array = new Uint8Array(0); // half a sample left over from the last push (0 or 1 byte)
    const sources = new Set<AudioBufferSourceNode>(); // scheduled, not finished yet
    let nextTime = 0; // when the next piece starts, on the context's clock

    let finished = false; // finish() was called
    let starting = false; // enough audio arrived, and the context is being woken
    let started = false; // sound is playing
    let settled = false; // over, for any reason
    let onStarted: (() => void) | null = null; // set by play(), so it also means "play() was called"
    let resolvePlay: (() => void) | null = null;

    function settle(): void {
        if (settled) return;
        settled = true;
        context.removeEventListener("statechange", onStateChange);
        sources.forEach((source) => source.stop());
        sources.clear();
        queue = [];
        resolvePlay?.();
    }

    // The system can suspend the audio mid-clip (a phone call on iOS). Suspended sound never fires `ended`,
    // so end the clip here instead of waiting for it.
    function onStateChange(): void {
        if (context.state !== "running") settle();
    }

    function settleIfDone(): void {
        if (started && finished && sources.size === 0) settle();
    }

    // Schedule everything queued as one piece, right after the piece before it.
    function schedule(): void {
        if (queuedSamples === 0) return;
        const buffer = context.createBuffer(1, queuedSamples, TTS_SAMPLE_RATE);
        const channel = buffer.getChannelData(0);
        let offset = 0;
        queue.forEach((samples) => {
            channel.set(samples, offset);
            offset += samples.length;
        });
        queue = [];
        queuedSamples = 0;

        // The network fell behind and the last piece has already ended: start a moment from now.
        if (nextTime < context.currentTime) nextTime = context.currentTime + TTS_SCHEDULE_LEAD_SECONDS;

        const source = context.createBufferSource();
        source.buffer = buffer;
        source.connect(context.destination);
        source.onended = () => {
            sources.delete(source);
            settleIfDone();
        };
        sources.add(source);
        source.start(nextTime);
        nextTime += buffer.duration;
    }

    // 1. Wait until play() was called and there's enough audio to start on (or no more is coming).
    // 2. Nothing to play at all -> over.
    // 3. Wake the context. Blocked -> over, without sound.
    // 4. Announce the start and schedule what's queued. Later pushes schedule themselves.
    async function tryStart(): Promise<void> {
        if (!onStarted || starting || settled) return;
        if (!finished && queuedSamples < TTS_PREBUFFER_SECONDS * TTS_SAMPLE_RATE) return;
        if (queuedSamples === 0) {
            settle();
            return;
        }
        starting = true;
        const running = await ensureRunning(context);
        if (settled) return; // stopped while waking
        if (!running) {
            settle();
            return;
        }
        started = true;
        context.addEventListener("statechange", onStateChange);
        onStarted();
        schedule();
    }

    function push(bytes: Uint8Array): void {
        if (settled) return;
        // The network can split the stream anywhere, even inside a 2-byte sample.
        const data = new Uint8Array(carry.length + bytes.length);
        data.set(carry);
        data.set(bytes, carry.length);
        const sampleCount = Math.floor(data.length / 2);
        carry = data.slice(sampleCount * 2);
        if (sampleCount === 0) return;

        const view = new DataView(data.buffer);
        const samples = new Float32Array(sampleCount);
        for (let i = 0; i < sampleCount; i++) samples[i] = view.getInt16(i * 2, true) / 32768;
        queue.push(samples);
        queuedSamples += sampleCount;

        if (started) schedule();
        else tryStart();
    }

    function finish(): void {
        finished = true;
        if (started) settleIfDone();
        else tryStart();
    }

    function play(onStart: () => void): Promise<void> {
        return new Promise((resolve) => {
            if (settled) { // stopped before its turn came
                resolve();
                return;
            }
            onStarted = onStart;
            resolvePlay = resolve;
            tryStart();
        });
    }

    return { push, finish, play, stop: settle };
}
