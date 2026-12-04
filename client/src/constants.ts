/**
 * App-wide constants. The ONE place the backend origin is written down, so the RTK Query
 * slice (api.ts) and the voice adapters (voice/speech.ts) can't drift apart.
 *
 * FULL origin, not a relative path, because the frontend (Vite :6173) and API (:8000) are
 * different origins and we use CORS, not a Vite proxy (see server/api.py's CORSMiddleware).
 *
 * The value comes from client/.env (VITE_API_BASE_URL) so a deploy can point at a real backend
 * without a code change. The `||` fallback keeps a fresh clone (no .env) running against local.
 */
import {
    Archive,
    ArrowsSplit,
    Circle,
    Cloud,
    Cube,
    Database,
    Desktop,
    Door,
    GearSix,
    GlobeHemisphereWest,
    Lightning,
    MagnifyingGlass,
    Queue,
    Square,
    TextT,
    type Icon,
} from "@phosphor-icons/react";
import type { DiagramNodeKind } from "./api";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

/**
 * Phase B — Supabase. Both values are PUBLIC BY DESIGN and ship inside the JS bundle;
 * anyone can read them out of devtools, and that is fine:
 *
 *   the URL      is just an address.
 *   the ANON KEY is a JWT that says "an anonymous visitor to this project". It grants
 *                exactly the access your Row-Level Security policies grant the `anon` role,
 *                and nothing more. It is NOT a password, and it is NOT the service_role key
 *                (which bypasses RLS and must never reach the browser or client/.env).
 *
 * That's the link between this file and the RLS migration: shipping this key is only safe
 * BECAUSE those policies exist. You proved it from the terminal — a plain GET to
 * <SUPABASE_URL>/rest/v1/questions with this key returns [] rather than the question bank.
 *
 * No `||` fallback here, unlike API_BASE_URL: a missing backend origin has a sane local
 * default, but a missing/wrong Supabase project does not — better to fail loudly in
 * supabase.ts than to point at nothing.
 */
export const SUPABASE_URL = import.meta.env.VITE_SUPABASE_URL;
export const SUPABASE_ANON_KEY = import.meta.env.VITE_SUPABASE_ANON_KEY;

/**
 * The "check your mic" watchdog. When the mic is armed but NO sound at all comes through it for this
 * long, we raise the "Still there? — check your mic" prompt (useNoInputPrompt). It fires only when
 * nothing was ever heard — a candidate who never started, or (the case it really catches) a wrong/dead
 * mic that isn't picking their voice up at all — and never ends the turn. Keep it generous so a
 * candidate simply composing their first sentence isn't nagged.
 */
export const NO_INPUT_TIMEOUT_MS = 10000;

/**
 * Tunables for the candidate's "speaking" indicator (the pulsing mic icon), driven by `hark`
 * watching the live mic stream — see useSpeaking (hooks.ts). This is a DISPLAY signal: hark just
 * answers "is there speech right now?" with its own built-in hysteresis so the icon doesn't flicker.
 *
 *   HARK_SPEAKING_THRESHOLD_DB — loudness (dBFS, negative) above which hark counts audio as speech.
 *                                hark's default is -50; RAISE toward 0 (e.g. -45) if room noise makes
 *                                the icon pulse when you're silent, LOWER (e.g. -60) if quiet speech
 *                                doesn't register.
 *   HARK_POLL_INTERVAL_MS       — how often (ms) hark samples the level. 100ms is its default — snappy
 *                                enough for an indicator without churning.
 */
export const HARK_SPEAKING_THRESHOLD_DB = -50;
export const HARK_POLL_INTERVAL_MS = 100;

/**
 * The chosen microphone persists across sessions in localStorage under this key, so a mic picked once
 * (in the in-session Settings modal) becomes the DEFAULT the next interview opens with — the fix for
 * "the mic doesn't take effect until a turn passes". SessionPage seeds micDeviceId from it and writes it
 * back on change; the stored value is a MediaDeviceInfo.deviceId, or "" for the system default.
 */
export const MIC_DEVICE_STORAGE_KEY = "ih.micDeviceId";

/**
 * The answer mode (voice/text) and TTS engine persist the same way as the mic, so what's picked on the
 * Interview settings page (or in the in-session Settings modal) is what the next interview opens with.
 */
export const ANSWER_MODE_STORAGE_KEY = "ih.answerMode";
export const TTS_ENGINE_STORAGE_KEY = "ih.ttsEngine";

/**
 * The microphone picker options (react-select shape). value "" is the system-default sentinel; a real
 * value is a MediaDeviceInfo.deviceId. Labels are blank until mic permission is granted, so useMicOptions
 * falls back to "Microphone N" until the meter/first recording populates the real device names.
 */
export type MicOption = { value: string; label: string };
export const DEFAULT_MIC_OPTION: MicOption = { value: "", label: "System default" };

/**
 * The resume banner's "Ignore" button dismisses the unfinished-session banner for a specific
 * interview WITHOUT abandoning it — the interview stays resumable, the banner just stops nagging.
 * The set of ignored interview ids is persisted here (a JSON array of slugs) so the dismissal
 * survives reloads; a NEWER unfinished interview isn't in the set, so it still surfaces. See
 * loadIgnoredInterviewIds / addIgnoredInterviewId in helpers.ts.
 */
export const IGNORED_INTERVIEWS_STORAGE_KEY = "ih.ignoredInterviewIds";

/**
 * The interview detail page's "save a question to practice" banner can be dismissed for good (every
 * interview, not one). "1" once dismissed; absent until then.
 */
export const SAVE_QUESTIONS_BANNER_DISMISSED_KEY = "ih.saveQuestionsBannerDismissed";

/**
 * How many recent interviews the dashboard's "Past interviews" card shows before "View all" takes over.
 * Sent as the page `size` so the server returns just this many (page 1, newest first). Shared with
 * useOnboardingSteps, which asks the SAME query ({ size, scored: true }) so its "first interview" check
 * is a cache hit on the dashboard.
 */
export const DASHBOARD_ROWS = 5;

/**
 * Tunables for the Settings modal's live mic-test meter (useMicLevel). The meter is driven by `hark`
 * (the same loudness library useSpeaking uses), whose volume_change reports the input level in dBFS
 * (~-100 silent .. 0 loud). We map that dB range onto the bar's 0..1 width, so it sits left when you're
 * quiet and "shoots right" as you talk. They live here, not inline, so the meter's feel is adjustable in
 * ONE place (same rule as the hark tunables above). The bar's motion is smoothed by a CSS width
 * transition, so there's no JS smoothing factor to tune.
 *
 *   MIC_LEVEL_FLOOR_DB — dB mapped to an EMPTY bar (0%). At/below this reads as silence. RAISE toward 0
 *                        (e.g. -55) if room noise keeps the bar off the floor when you're not talking.
 *   MIC_LEVEL_CEIL_DB  — dB mapped to a FULL bar (100%). LOWER toward the floor if a normal speaking
 *                        volume never fills the bar; RAISE toward 0 if it pins to the right too easily.
 *   MIC_SILENCE_LEVEL  — mapped level (0..1) below which the input counts as "quiet". Sustained quiet
 *                        flips the "no audio detected" warning.
 *   MIC_SILENCE_MS     — how long (ms) the level must stay below MIC_SILENCE_LEVEL before we show
 *                        "no audio detected" — long enough not to fire in the gaps between words.
 */
export const MIC_LEVEL_FLOOR_DB = -60;
export const MIC_LEVEL_CEIL_DB = -10;
export const MIC_SILENCE_LEVEL = 0.05;
export const MIC_SILENCE_MS = 2500;

/**
 * Profile pictures — the client-direct Supabase Storage upload (see profile/AvatarCard + supabase.ts).
 *
 *   AVATAR_BUCKET         — the public Storage bucket name; must match the one created by
 *                           server/db/policies/storage_avatars_bucket.sql. The object path is
 *                           `<uid>/avatar` (avatarObjectPath in helpers.ts), and storage RLS lets a
 *                           user write only under their own `<uid>/` folder.
 *   AVATAR_MAX_BYTES      — client-side size cap (2 MB). A pre-flight guard so we never push a huge
 *                           file at Storage; the real limits are the bucket's, this is just courtesy.
 *   AVATAR_ACCEPTED_TYPES — the image MIME types we accept, doubling as the <input accept> list.
 */
export const AVATAR_BUCKET = "avatars";
export const AVATAR_MAX_BYTES = 2 * 1024 * 1024;
export const AVATAR_ACCEPTED_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"];

/**
 * The pasted job description's length window — mirrors JD_MIN_CHARS / JD_MAX_CHARS in server/api.py
 * (400 below, 413 above). Checked in the New-job form so the paid extraction call is never sent with a
 * paste the server would reject anyway.
 */
export const JD_MIN_CHARS = 100;
export const JD_MAX_CHARS = 20_000;

/**
 * The candidate background's caps — mirror server/api.py (field lengths) and server/tools/background.py
 * (counts). Checked in the Profile page's forms so a save never round-trips just to be rejected; the Add
 * buttons disable at the count caps.
 */
export const BACKGROUND_NAME_MAX_CHARS = 128;
export const BACKGROUND_DESCRIPTION_MAX_CHARS = 1500;
export const BACKGROUND_URL_MAX_CHARS = 512;
export const MAX_EXPERIENCES = 15;
export const MAX_PROJECTS = 15;
export const MAX_SKILLS = 50;

/**
 * The resume import on the Profile page (POST /api/profile/resume/parse). RESUME_MAX_BYTES mirrors
 * RESUME_MAX_MB in server/api.py, so an oversized file is caught before the upload. The server decides
 * the real type from the file's own bytes; these are the courtesy check and the <input accept> list.
 * Extensions as well as MIME types, since some browsers report an empty `type` for a .docx.
 */
export const RESUME_MAX_BYTES = 5 * 1024 * 1024;
export const RESUME_ACCEPTED_EXTENSIONS = [".pdf", ".docx"];
export const RESUME_ACCEPTED_TYPES = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
];

/**
 * A candidate's own question's length caps — mirror CUSTOM_QUESTION_TITLE_MAX / CUSTOM_QUESTION_TEXT_MAX /
 * CUSTOM_QUESTION_NOTES_MAX in server/api.py. Checked in the question form so the paid grading-guide call
 * is never sent with input the server would reject.
 */
export const CUSTOM_QUESTION_TITLE_MAX_CHARS = 100;
export const CUSTOM_QUESTION_TEXT_MAX_CHARS = 2000;
export const CUSTOM_QUESTION_NOTES_MAX_CHARS = 2000;

/**
 * The two KINDS of interview as the UI names them: a "Job" interview is a round written for a saved
 * job (the code/API call it a simulation — `job_id` is set), a "Practice" interview asks role + level
 * bank questions (`job_id` null). "all" is the list filters' no-filter value. The past-interview lists
 * filter on it through the API's `simulation` param (see simulationParam in helpers.ts).
 */
export const INTERVIEW_KINDS = [
    { value: "all", label: "All" },
    { value: "job", label: "Job" },
    { value: "practice", label: "Practice" },
] as const;
export type InterviewKind = (typeof INTERVIEW_KINDS)[number]["value"];

/**
 * The time limits offered at kickoff (react-select shape), in minutes; null = no limit. Mirrors
 * TIME_LIMIT_MINUTES in server/api.py, which 400s any other value. The clock runs only during the
 * candidate's turns (see useTurnCountdown), so LLM and TTS latency never cost them time.
 */
export type TimeLimitOption = { value: number | null; label: string };
export const TIME_LIMIT_OPTIONS: TimeLimitOption[] = [
    { value: null, label: "No time limit" },
    { value: 15, label: "15 minutes" },
    { value: 30, label: "30 minutes" },
    { value: 45, label: "45 minutes" },
    { value: 60, label: "60 minutes" },
];
export const DEFAULT_TIME_LIMIT_OPTION = TIME_LIMIT_OPTIONS[0];

/** Under this much time left, a timed interview's countdown turns to its warning color. */
export const TIME_LOW_WARNING_MS = 60_000;

/** How the candidate answers in an interview: speaking (STT) or typing. */
export type AnswerMode = "voice" | "text";

// A visible transcript line in the interview session. `id` is a STABLE key so a specific interviewer
// bubble can be revealed later by id (race-safe even if other lines were appended meanwhile); `pending` =
// an interviewer turn whose audio is still synthesizing — we withhold the real text until useSpeak's
// onReady fires so text + voice land together.
// `diagramUpdated` = a "you" turn that changed the design on the canvas (shows a tag under it).
export type TranscriptLine = {
    id: number;
    who: "interviewer" | "you";
    text: string;
    // interviewer lines only: the question alone, without the reaction. Voice mode headlines it so a
    // long reaction can't push the controls off screen; `text` (the full reply) still fills the rail.
    prompt?: string;
    // true while the headline is showing the interviewer's REMARK (spoken before the question): `prompt`
    // holds the remark until the question's clip starts and swaps it in. Drives the kicker's wording.
    remark?: boolean;
    pending?: boolean;
    diagramUpdated?: boolean;
};

/**
 * The coding round's editor languages — the slug is what POST /api/answer sends as `language` (and so
 * the fence's info string the model and the grader read); the label is the picker's. CodingPanel maps
 * each slug to its CodeMirror syntax extension. The chosen language persists across coding rounds under
 * CODE_LANGUAGE_STORAGE_KEY, like the mic.
 */
export const CODE_LANGUAGES = [
    { value: "python", label: "Python" },
    { value: "javascript", label: "JavaScript" },
    { value: "typescript", label: "TypeScript" },
    { value: "java", label: "Java" },
    { value: "cpp", label: "C++" },
] as const;
export type CodeLanguage = (typeof CODE_LANGUAGES)[number]["value"];
export const DEFAULT_CODE_LANGUAGE: CodeLanguage = "python";
export const CODE_LANGUAGE_STORAGE_KEY = "ih.codeLanguage";

/**
 * The coding panel's editor preferences (the gear next to the language picker). Persisted as one JSON
 * blob under EDITOR_SETTINGS_STORAGE_KEY so they follow the candidate across rounds.
 *
 *   fontSize     — px, 12–24; applied through the editor theme (CodeMirror has no font-size option).
 *   keymap       — extra key bindings on top of the defaults (Vim/Emacs via @replit/codemirror-*).
 *   tabSize      — the width of a tab AND what one indent inserts (that many spaces).
 *   autocomplete — OFF by default: most real coding interviews hand you a plain editor.
 */
export type EditorKeymap = "default" | "vim" | "emacs";
export type EditorSettings = {
    fontSize: number;
    keymap: EditorKeymap;
    tabSize: 2 | 4;
    autocomplete: boolean;
};
export const DEFAULT_EDITOR_SETTINGS: EditorSettings = {
    fontSize: 14,
    keymap: "default",
    tabSize: 4,
    autocomplete: false,
};
// Every whole px size from 12 to 24, as react-select options.
export const EDITOR_FONT_SIZES: { value: number; label: string }[] = Array.from({ length: 13 }, (_, i) => ({
    value: 12 + i,
    label: `${12 + i}px`,
}));
export const EDITOR_KEYMAPS: { value: EditorKeymap; label: string }[] = [
    { value: "default", label: "Default" },
    { value: "vim", label: "Vim" },
    { value: "emacs", label: "Emacs" },
];
export const EDITOR_SETTINGS_STORAGE_KEY = "ih.editorSettings";

/**
 * The pause between an interviewer reply's spoken clips (remark, then question) on the neural voice.
 * Without it the next clip starts the instant the last one ends, which sounds clipped; a beat reads as
 * the interviewer finishing a thought before asking. The browser voice queues its utterances natively.
 */
export const TTS_CLIP_GAP_MS = 600;

/**
 * Playing the neural voice while it downloads (voice/pcmClip.ts).
 *
 *   TTS_SAMPLE_RATE            — Hz of the audio /api/tts streams. Must match what TTS_MODEL produces
 *                                (server/routers/audio.py), or the voice plays at the wrong speed.
 *   TTS_PREBUFFER_SECONDS      — audio to collect before starting. RAISE if the voice stutters on a slow
 *                                connection, LOWER to start sooner.
 *   TTS_SCHEDULE_LEAD_SECONDS  — how far ahead to schedule the first piece, or the next one after a stall.
 *   TTS_AUTOPLAY_TIMEOUT_MS    — how long to wait for the browser to allow sound before showing the text
 *                                without it.
 */
export const TTS_SAMPLE_RATE = 24_000;
export const TTS_PREBUFFER_SECONDS = 0.2;
export const TTS_SCHEDULE_LEAD_SECONDS = 0.05;
export const TTS_AUTOPLAY_TIMEOUT_MS = 1000;

/**
 * What the interviewer SAYS (and the live transcript shows) in place of a coding problem's statement —
 * the full statement lives in the coding panel, and reading a problem aloud is useless to a candidate.
 * The detail page still shows the stored full text.
 *
 * It asks for the complexity UP FRONT, explicitly: the coding rubric grades it, and a candidate who
 * wasn't asked could otherwise lose points on a turn where the interviewer never probed for it.
 */
export const CODING_PROBLEM_CUE =
    "Here's your problem. It's in the panel on the right. Take a minute to read it, then walk me through " +
    "your approach, and be sure to state the time and space complexity of your solution.";

/**
 * The system-design canvas's palette. Mirrors NodeKind in server/diagram.py: add a kind in BOTH places.
 * `shape` is how DiagramNode draws it (a cylinder for a database, a free-floating note for text, ...);
 * the label is the palette's and the default a new node shows until it's named.
 */
export type DiagramNodeShape = "rounded" | "rect" | "cylinder" | "circle" | "text";
export const DIAGRAM_NODE_KINDS: { kind: DiagramNodeKind; label: string; icon: Icon; shape: DiagramNodeShape }[] = [
    { kind: "client", label: "Client", icon: Desktop, shape: "rounded" },
    { kind: "load_balancer", label: "Load balancer", icon: ArrowsSplit, shape: "rounded" },
    { kind: "api_gateway", label: "API gateway", icon: Door, shape: "rounded" },
    { kind: "service", label: "Service", icon: Cube, shape: "rounded" },
    { kind: "worker", label: "Worker", icon: GearSix, shape: "rounded" },
    { kind: "database", label: "Database", icon: Database, shape: "cylinder" },
    { kind: "cache", label: "Cache", icon: Lightning, shape: "rounded" },
    { kind: "queue", label: "Queue", icon: Queue, shape: "rounded" },
    { kind: "blob_storage", label: "Blob storage", icon: Archive, shape: "rounded" },
    { kind: "cdn", label: "CDN", icon: GlobeHemisphereWest, shape: "rounded" },
    { kind: "search", label: "Search", icon: MagnifyingGlass, shape: "rounded" },
    { kind: "external", label: "External", icon: Cloud, shape: "rounded" },
    { kind: "box", label: "Box", icon: Square, shape: "rect" },
    { kind: "circle", label: "Circle", icon: Circle, shape: "circle" },
    { kind: "text", label: "Note", icon: TextT, shape: "text" },
];
// The server's caps (server/diagram.py), enforced in the inspector and the palette so a send never 422s.
export const DIAGRAM_MAX_NODES = 60;
export const DIAGRAM_MAX_EDGES = 120;
export const DIAGRAM_MAX_LABEL_CHARS = 80;
export const DIAGRAM_MAX_NOTES_CHARS = 500;
// Node positions snap to this grid (px), and the background dots are drawn on it.
export const DIAGRAM_GRID = 16;
// Each paste lands this many grid steps down-right of the last, so repeated pastes cascade.
export const DIAGRAM_PASTE_OFFSET_STEPS = 2;
// How many canvas edits undo can step back through (the oldest drop off).
export const DIAGRAM_HISTORY_LIMIT = 50;
// The dataTransfer type a palette item carries while it's dragged onto the canvas.
export const DIAGRAM_DRAG_MIME = "application/x-diagram-kind";
// What the server records as the answer of a diagram-only turn (server/api.py). The live transcript
// shows the same, so it matches what the detail page and a resume will show.
export const DIAGRAM_ONLY_ANSWER = "(updated the diagram)";

export const PAGE_SIZE = 12
// The shimmer look for loading placeholders — animation + shape + fill only. Each consumer adds its
// own height (and inline-block/width) so one bar's dimensions don't leak into every skeleton.
export const SHIMMER = "animate-pulse rounded bg-neutral-800";
