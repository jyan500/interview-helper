/**
 * Small, dependency-free UI helpers shared across pages. Pure functions only — no React, no
 * network, no module state — so they're trivial to reuse and to reason about.
 */
import type { FetchPage, PageAdditional, SelectOption } from "./components/AsyncPaginateSelect";
import type { Edge, Node } from "@xyflow/react";
import type { GroupBase } from "react-select";
import type { LoadOptions } from "react-select-async-paginate";
import type { User } from "@supabase/supabase-js";
import type {
    BasePageItem,
    DiagramDoc,
    DiagramNodeKind,
    Experience,
    ImportedExperience,
    ImportedProject,
    PlanQuestion,
    Project,
    SkillItem,
} from "./api";
import type { TtsEngine } from "./voice/speech";
import {
    ANSWER_MODE_STORAGE_KEY,
    AVATAR_ACCEPTED_TYPES,
    AVATAR_MAX_BYTES,
    CODE_LANGUAGE_STORAGE_KEY,
    CODE_LANGUAGES,
    DEFAULT_CODE_LANGUAGE,
    DEFAULT_EDITOR_SETTINGS,
    DIAGRAM_NODE_KINDS,
    EDITOR_FONT_SIZES,
    EDITOR_KEYMAPS,
    EDITOR_SETTINGS_STORAGE_KEY,
    IGNORED_INTERVIEWS_STORAGE_KEY,
    MIC_DEVICE_STORAGE_KEY,
    RESUME_ACCEPTED_EXTENSIONS,
    RESUME_MAX_BYTES,
    TTS_ENGINE_STORAGE_KEY,
    type AnswerMode,
    type CodeLanguage,
    type EditorSettings,
    type InterviewKind,
} from "./constants";

/**
 * Two-letter initials for an avatar, derived from a display name or, failing that, an email.
 *   "Jane Yan"        -> "JY"   (first letter of the first two words)
 *   "jyan500@..."     -> "JY"   (first two characters, when there's only one token)
 *   "" / undefined    -> "You"  (never render a blank avatar)
 */
export function initialsFrom(name?: string, email?: string): string {
    const src = (name || email || "").trim();
    if (!src) return "You";
    const parts = src.split(/\s+/);
    if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
    return src.slice(0, 2).toUpperCase();
}

/**
 * The Storage object path for a user's avatar: `<uid>/avatar`. The FIRST path segment is the auth
 * uid, which is exactly what the bucket's RLS policies compare against (they only permit a write
 * where `(storage.foldername(name))[1] = auth.uid()`), so this is what confines an upload to the
 * user's own folder. One fixed name per user (upsert overwrites the previous picture) — cache-busting
 * is done on the URL, not by unique filenames (which would leave orphans).
 */
export function avatarObjectPath(uid: string): string {
    return `${uid}/avatar`;
}

/**
 * Pre-flight validation for a chosen avatar file — returns a human error string, or null when the
 * file is acceptable. A courtesy check before we hand the file to Storage: the wrong type or an
 * oversized image is caught here with a clear message instead of a raw Storage error. The real
 * limits are the bucket's; these just mirror them (AVATAR_ACCEPTED_TYPES / AVATAR_MAX_BYTES).
 */
export function validateAvatarFile(file: File): string | null {
    if (!AVATAR_ACCEPTED_TYPES.includes(file.type)) {
        return "Please choose a JPEG, PNG, WebP, or GIF image.";
    }
    if (file.size > AVATAR_MAX_BYTES) {
        return `Image must be under ${Math.round(AVATAR_MAX_BYTES / (1024 * 1024))} MB.`;
    }
    return null;
}

/**
 * Pre-flight validation for a chosen resume file: a human error string, or null when it's acceptable.
 * Checks the EXTENSION (a .docx often arrives with an empty `file.type`); the server re-checks the
 * file's real bytes, so this only saves a paid round trip on an obvious mistake.
 */
export function validateResumeFile(file: File): string | null {
    const name = file.name.toLowerCase();
    if (!RESUME_ACCEPTED_EXTENSIONS.some((extension) => name.endsWith(extension))) {
        return "Please choose a PDF or Word (.docx) file.";
    }
    if (file.size > RESUME_MAX_BYTES) {
        return `Resumes must be under ${Math.round(RESUME_MAX_BYTES / (1024 * 1024))} MB.`;
    }
    return null;
}

/**
 * A count with its noun, pluralized by a trailing "s" unless a plural is given.
 *   countLabel(1, "role") -> "1 role"     countLabel(3, "role") -> "3 roles"
 */
export function countLabel(count: number, singular: string, plural = `${singular}s`): string {
    return `${count} ${count === 1 ? singular : plural}`;
}

/**
 * The key two background entries are compared on to flag a likely duplicate: each part trimmed and
 * lowercased, joined. ("Backend Engineer", "Acme ") and ("backend engineer", "acme") match.
 */
export function duplicateKey(...parts: string[]): string {
    return parts.map((part) => part.trim().toLowerCase()).join("|");
}

/**
 * The resume review form's values (ResumeReviewModal): a row per role and project, plus the NEW skills.
 * Form values are strings, so a missing date or link is "". `duplicate` rides in the values (it's never
 * an input) so it stays with its row when saved rows are removed from the array. `skills` holds only
 * skills the profile doesn't have yet; saving sends them together with the saved ones.
 */
export type RoleDraft = {
    include: boolean;
    duplicate: boolean;
    title: string;
    company: string;
    start: string;
    end: string;
    current: boolean;
    description: string;
};
export type ProjectDraft = {
    include: boolean;
    duplicate: boolean;
    name: string;
    url: string;
    description: string;
};
export type ResumeReviewFields = {
    roles: RoleDraft[];
    projects: ProjectDraft[];
    skills: SelectOption[];
};

/**
 * The resume review form's default values: one draft per imported role and project, and the new skills.
 *
 * 1. Flag likely duplicates of what's already saved: same title + company for a role, same name for a
 *    project (duplicateKey, so case and stray spaces don't matter).
 * 2. Check the rest in the resume's order until the free slots (`remaining`) run out; duplicates and
 *    anything past the cap start unchecked.
 * 3. Turn nulls into "" for the inputs.
 * 4. Keep only the skills the profile doesn't already have, as picker options.
 *
 *   buildResumeDrafts(
 *       { experiences: [Backend Engineer @ Acme, Intern @ Foo], projects: [], skills: [Go, Python] },
 *       { experiences: [backend engineer @ acme], projects: [], skills: [Python] },
 *       { roles: 14, projects: 15 },
 *   ) -> roles: [{ ...Acme, include: false, duplicate: true }, { ...Foo, include: true, duplicate: false }],
 *      skills: [{ value: "go", label: "Go" }]
 */
export function buildResumeDrafts(
    imported: { experiences: ImportedExperience[]; projects: ImportedProject[]; skills: SkillItem[] },
    saved: { experiences: Experience[]; projects: Project[]; skills: SkillItem[] },
    remaining: { roles: number; projects: number },
): ResumeReviewFields {
    // 1. what's already on the profile
    const savedRoleKeys = new Set(saved.experiences.map((role) => duplicateKey(role.title, role.company)));
    const savedProjectKeys = new Set(saved.projects.map((project) => duplicateKey(project.name)));

    // 2 + 3. check in order while slots last
    let roleSlots = remaining.roles;
    const roles = imported.experiences.map((role) => {
        const duplicate = savedRoleKeys.has(duplicateKey(role.title, role.company));
        const include = !duplicate && roleSlots > 0;
        if (include) roleSlots--;
        return {
            include,
            duplicate,
            title: role.title,
            company: role.company,
            start: role.start ?? "",
            end: role.end ?? "",
            current: role.current,
            description: role.description,
        };
    });

    let projectSlots = remaining.projects;
    const projects = imported.projects.map((project) => {
        const duplicate = savedProjectKeys.has(duplicateKey(project.name));
        const include = !duplicate && projectSlots > 0;
        if (include) projectSlots--;
        return {
            include,
            duplicate,
            name: project.name,
            url: project.url ?? "",
            description: project.description,
        };
    });

    // 4. the parsed skills that aren't in the saved set (in the first list but not the second)
    const savedSkillSlugs = new Set(saved.skills.map((skill) => skill.slug));
    const skills = imported.skills
        .filter((skill) => !savedSkillSlugs.has(skill.slug))
        .map((skill) => ({ value: skill.slug, label: skill.name }));

    return { roles, projects, skills };
}

/**
 * The candidate's chosen microphone, persisted so it survives across interviews and becomes the DEFAULT
 * the next session opens with (see MIC_DEVICE_STORAGE_KEY) — the reason a mic picked in the Settings
 * modal takes effect immediately next time instead of "not until a turn passes". A missing value falls
 * back to "" (system default); the stored value is a MediaDeviceInfo.deviceId.
 */
export function loadStoredMicDeviceId(): string {
    return localStorage.getItem(MIC_DEVICE_STORAGE_KEY) ?? "";
}

export function saveStoredMicDeviceId(deviceId: string): void {
    localStorage.setItem(MIC_DEVICE_STORAGE_KEY, deviceId);
}

/**
 * The answer mode the next interview opens in (see ANSWER_MODE_STORAGE_KEY). An unknown or missing
 * value falls back to voice.
 */
export function loadStoredAnswerMode(): AnswerMode {
    return localStorage.getItem(ANSWER_MODE_STORAGE_KEY) === "text" ? "text" : "voice";
}

export function saveStoredAnswerMode(mode: AnswerMode): void {
    localStorage.setItem(ANSWER_MODE_STORAGE_KEY, mode);
}

/**
 * The TTS engine the interviewer speaks with (see TTS_ENGINE_STORAGE_KEY). An unknown or missing value
 * falls back to the free browser engine, so nobody spends tokens without choosing to. "openai" is what
 * the neural voice was saved as before it moved to Gemini.
 */
export function loadStoredTtsEngine(): TtsEngine {
    const stored = localStorage.getItem(TTS_ENGINE_STORAGE_KEY);
    return stored === "neural" || stored === "openai" ? "neural" : "browser";
}

export function saveStoredTtsEngine(engine: TtsEngine): void {
    localStorage.setItem(TTS_ENGINE_STORAGE_KEY, engine);
}

/**
 * The coding panel's language, persisted so the next coding round opens in the one last used. An
 * unknown or missing value falls back to the default.
 */
export function loadStoredCodeLanguage(): CodeLanguage {
    const stored = localStorage.getItem(CODE_LANGUAGE_STORAGE_KEY);
    return CODE_LANGUAGES.find((l) => l.value === stored)?.value ?? DEFAULT_CODE_LANGUAGE;
}

export function saveStoredCodeLanguage(language: CodeLanguage): void {
    localStorage.setItem(CODE_LANGUAGE_STORAGE_KEY, language);
}

/**
 * The coding editor's preferences, persisted as one JSON blob. Each field is validated on its own
 * against the allowed values, so a stale or hand-edited blob keeps what's still valid and falls back
 * to the default for the rest, instead of dropping everything.
 */
export function loadStoredEditorSettings(): EditorSettings {
    const raw = localStorage.getItem(EDITOR_SETTINGS_STORAGE_KEY);
    const stored: Partial<EditorSettings> = raw ? JSON.parse(raw) : {};
    const d = DEFAULT_EDITOR_SETTINGS;
    return {
        fontSize: EDITOR_FONT_SIZES.find((s) => s.value === stored.fontSize)?.value ?? d.fontSize,
        keymap: EDITOR_KEYMAPS.find((k) => k.value === stored.keymap)?.value ?? d.keymap,
        tabSize: stored.tabSize === 2 || stored.tabSize === 4 ? stored.tabSize : d.tabSize,
        autocomplete: typeof stored.autocomplete === "boolean" ? stored.autocomplete : d.autocomplete,
    };
}

export function saveStoredEditorSettings(settings: EditorSettings): void {
    localStorage.setItem(EDITOR_SETTINGS_STORAGE_KEY, JSON.stringify(settings));
}

/**
 * The combined turn a coding answer becomes — the same fold POST /api/answer does server-side (the
 * spoken/typed text, then the code as a ```lang fence), so the live transcript shows exactly what gets
 * stored. Code alone is a valid turn; with no code this is just the text.
 */
export function withCodeFence(text: string, code: string | undefined, language: string): string {
    if (!code?.trim()) return text;
    const fence = "```" + language + "\n" + code.trimEnd() + "\n```";
    return text.trim() ? `${text.trimEnd()}\n\n${fence}` : fence;
}

/**
 * The editor's starting text for a problem in a language: its starter code (LeetCode's signature with an empty
 * body, for a bank coding problem), or "" when it has none.
 */
export function starterCode(question: PlanQuestion | null | undefined, language: CodeLanguage): string {
    return question?.starter_code?.[language] ?? "";
}

/**
 * Whether the editor holds code of the candidate's own: not empty, and not just the untouched starter code (an
 * unedited stub isn't an answer, so it isn't sent).
 */
export function hasOwnCode(code: string, question: PlanQuestion | null | undefined, language: CodeLanguage): boolean {
    return code.trim() !== "" && code.trim() !== starterCode(question, language).trim();
}

/** One run of a message: plain prose, or a fenced code block (its info string + body). */
export type MessagePart = { kind: "text"; text: string } | { kind: "code"; language: string; code: string };

// A ``` fence: an optional info string on the opening line, then the body up to the closing ```.
const FENCE_RE = /```([^\n`]*)\n([\s\S]*?)\n?```/g;

/**
 * Split a message into prose and fenced code, in order, so a transcript can render the code as a <pre>
 * that keeps its indentation. Blank prose between parts is dropped; a message without a fence is one
 * text part.
 */
export function splitFencedCode(text: string): MessagePart[] {
    const parts: MessagePart[] = [];
    let last = 0;
    for (const m of text.matchAll(FENCE_RE)) {
        const start = m.index ?? 0;
        const before = text.slice(last, start).trim();
        if (before) parts.push({ kind: "text", text: before });
        parts.push({ kind: "code", language: m[1].trim(), code: m[2] });
        last = start + m[0].length;
    }
    const rest = text.slice(last).trim();
    if (rest) parts.push({ kind: "text", text: rest });
    return parts;
}

/** Code sent for one problem, as the coding panel restores it on resume. */
export interface SentCode {
    byLanguage: Partial<Record<CodeLanguage, string>>; // the latest block per editor language
    last: { language: CodeLanguage; code: string } | null; // the most recent block overall
}

/**
 * The fenced code in a problem's answers (oldest-first) — seeds the editor's per-language drafts on
 * resume. Code can be re-sent (e.g. a fix after review), so a later block for a language replaces an
 * earlier one. A fence whose info string isn't an editor language is skipped.
 */
export function sentCodeByLanguage(answers: string[]): SentCode {
    const result: SentCode = { byLanguage: {}, last: null };
    for (const answer of answers) {
        for (const part of splitFencedCode(answer)) {
            if (part.kind !== "code") continue;
            const language = CODE_LANGUAGES.find((l) => l.value === part.language)?.value;
            if (!language) continue;
            result.byLanguage[language] = part.code;
            result.last = { language, code: part.code };
        }
    }
    return result;
}

/**
 * The system-design canvas in React Flow's terms. A node's data is the DiagramDoc node minus its id and
 * position (React Flow keeps those on the node); an edge keeps its label and direction in `data`, and
 * DiagramPanel derives the drawn label, arrowheads and attachment sides from it.
 */
export type DiagramNodeData = { kind: DiagramNodeKind; label: string; notes: string };
export type DiagramFlowNode = Node<DiagramNodeData, "diagram">;
export type DiagramEdgeData = { label: string; bidirectional: boolean };
export type DiagramFlowEdge = Edge<DiagramEdgeData>;

/** A palette kind's label, icon and shape (DIAGRAM_NODE_KINDS has every kind the server accepts). */
export function diagramKindInfo(kind: DiagramNodeKind): (typeof DIAGRAM_NODE_KINDS)[number] {
    const matches = DIAGRAM_NODE_KINDS.filter((info) => info.kind === kind);
    return matches[0] ?? DIAGRAM_NODE_KINDS[0];
}

/**
 * Which sides of two nodes a connection should leave and enter by: the pair that face each other.
 * DiagramDoc doesn't store handles (the server and the LLMs don't care which side an arrow touches), so
 * the canvas derives them each render, and an edge re-routes as its nodes move. Returns handle ids
 * ("top" | "right" | "bottom" | "left"), matching DiagramNode's handles.
 *
 *  
 *  Example:
    [API] ─────────► [DB]          dx = +300, dy = +20  → horizontal, dx > 0
                                → ["right", "left"]

     [Client]                       dx = +10, dy = +200  → vertical, dy > 0
        │                           → ["bottom", "top"]
        ▼
    [DB]

    [Cache] ◄────── [Service]      dx = -250, dy = 0    → horizontal, dx < 0
                                    → ["left", "right"]
 */
export function facingHandles(source: DiagramFlowNode, target: DiagramFlowNode): [string, string] {
    // 1. Each node's center: `position` is its top-left corner, `measured` its rendered size (absent
    //    on the very first render, before React Flow has measured it; the corner is close enough then).
    const sourceX = source.position.x + (source.measured?.width ?? 0) / 2;
    const sourceY = source.position.y + (source.measured?.height ?? 0) / 2;
    const targetX = target.position.x + (target.measured?.width ?? 0) / 2;
    const targetY = target.position.y + (target.measured?.height ?? 0) / 2;

    // 2. How far apart the centers are on each axis. dx > 0: the target is to the RIGHT of the source;
    //    dy > 0: the target is BELOW it (screen y grows downward).
    const dx = targetX - sourceX;
    const dy = targetY - sourceY;

    // 3. The axis they're further apart on wins, then the sides along it that face each other:
    //    side by side -> right/left, stacked -> bottom/top.
    if (Math.abs(dx) > Math.abs(dy)) {
        return dx > 0 ? ["right", "left"] : ["left", "right"];
    }
    return dy > 0 ? ["bottom", "top"] : ["top", "bottom"];
}

/** A blank canvas: what a new system-design question opens with. */
export function emptyDiagram(): DiagramDoc {
    return { version: 1, nodes: [], edges: [] };
}

/** React Flow's state -> our slim wire shape. Drops selection, size and everything else UI-only. */
export function toDiagramDoc(nodes: DiagramFlowNode[], edges: DiagramFlowEdge[]): DiagramDoc {
    return {
        version: 1,
        nodes: nodes.map((node) => ({
            id: node.id,
            kind: node.data.kind,
            label: node.data.label,
            notes: node.data.notes,
            x: Math.round(node.position.x),
            y: Math.round(node.position.y),
        })),
        edges: edges.map((edge) => ({
            id: edge.id,
            source: edge.source,
            target: edge.target,
            label: edge.data?.label ?? "",
            bidirectional: edge.data?.bidirectional ?? false,
        })),
    };
}

/** Our wire shape -> React Flow's state (a resume's saved diagram). */
export function fromDiagramDoc(doc: DiagramDoc): { nodes: DiagramFlowNode[]; edges: DiagramFlowEdge[] } {
    return {
        nodes: doc.nodes.map((node) => ({
            id: node.id,
            type: "diagram",
            position: { x: node.x, y: node.y },
            data: { kind: node.kind, label: node.label, notes: node.notes },
        })),
        edges: doc.edges.map((edge) => ({
            id: edge.id,
            source: edge.source,
            target: edge.target,
            data: { label: edge.label, bidirectional: edge.bidirectional },
        })),
    };
}

/**
 * The diagram's CONTENT, blind to layout and ids: two diagrams with the same signature read the same to
 * the interviewer. Mirrors the server's change test (it compares serialize_diagram texts), which 400s a
 * text-less turn whose diagram only moved, so the session enables a diagram-only send only when this
 * changed. Edges refer to nodes by position in the list, so re-creating a node isn't a change by itself.
 */
export function diagramSignature(doc: DiagramDoc): string {
    const indexById = new Map<string, number>();
    doc.nodes.forEach((node, i) => indexById.set(node.id, i));
    return JSON.stringify({
        nodes: doc.nodes.map((node) => [node.kind, node.label.trim(), node.notes.trim()]),
        edges: doc.edges.map((edge) => [
            indexById.get(edge.source),
            indexById.get(edge.target),
            edge.label.trim(),
            edge.bidirectional,
        ]),
    });
}

/**
 * Whether two diagrams are the same INCLUDING layout: what decides if the canvas rides along with the
 * next answer (a moved node is sent, so positions persist). Compared field by field, not with
 * JSON.stringify, because a diagram back from the server (JSONB) has its keys in a different order.
 * 1. Same content (diagramSignature: kinds, names, notes, connections).
 * 2. Same node count and ids, in order (so a delete + re-add counts as a change to send).
 * 3. Every node at the same position.
 */
export function diagramsEqual(a: DiagramDoc, b: DiagramDoc): boolean {
    if (diagramSignature(a) !== diagramSignature(b)) return false;
    if (a.nodes.length !== b.nodes.length) return false;
    return a.nodes.every((node, i) => {
        const other = b.nodes[i];
        return node.id === other.id && node.x === other.x && node.y === other.y;
    });
}

/**
 * An interviewer message with the coding problem's statement swapped for `cue` — what's spoken and shown
 * in the live session, since the statement itself sits in the coding panel. A message that doesn't
 * quote the statement (a reaction, a probe) comes back unchanged.
 */
export function cueProblem(message: string, problemText: string | undefined, cue: string): string {
    return problemText && message.includes(problemText) ? message.replace(problemText, cue) : message;
}

/**
 * An interviewer reply split into the clips it's spoken as: the remark, then the rest (the question,
 * follow-up or closing line). One clip when there's no remark, or when `message` doesn't start with it.
 *
 *   splitReply("Nice tradeoff.\n\nLet's move on to the next question. Why us?", "Nice tradeoff.")
 *     -> ["Nice tradeoff.", "Let's move on to the next question. Why us?"]
 *   splitReply("Could you clarify X?", undefined) -> ["Could you clarify X?"]
 */
export function splitReply(message: string, reaction: string | undefined): string[] {
    if (!reaction || !message.startsWith(reaction)) return [message];
    return [reaction, message.slice(reaction.length).trim()];
}

/**
 * The interview ids the user has "Ignore"d on the resume banner (see IGNORED_INTERVIEWS_STORAGE_KEY).
 * Stored as a JSON array of slugs; a malformed/missing value reads as an empty list. Ignoring hides
 * the banner for THAT interview only — it stays resumable, and a newer unfinished one still shows.
 */
export function loadIgnoredInterviewIds(): string[] {
    const raw = localStorage.getItem(IGNORED_INTERVIEWS_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
}

export function addIgnoredInterviewId(interviewId: string): void {
    const ids = loadIgnoredInterviewIds();
    if (ids.includes(interviewId)) return;
    localStorage.setItem(IGNORED_INTERVIEWS_STORAGE_KEY, JSON.stringify([...ids, interviewId]));
}

/**
 * A compact "09/10/2026" date for the interview tables, from an ISO timestamp
 * (InterviewSummary.created_at). en-US fixes the mm/dd/yyyy ordering regardless of the viewer's locale.
 */
export function formatShortDate(iso: string): string {
    return new Date(iso).toLocaleDateString("en-US", { month: "2-digit", day: "2-digit", year: "numeric" });
}

/**
 * A "Jan 2022" label from the background API's month-granular "YYYY-MM" string (a role's start/end).
 * Built from the parts in LOCAL time on purpose: `new Date("2022-01")` parses as UTC midnight, which a
 * US timezone renders as Dec 2021. The one deliberate exception to formatShortDate: a résumé date has no
 * day, so mm/dd/yyyy would invent one.
 */
export function formatMonthYear(month: string): string {
    const [year, monthNumber] = month.split("-").map(Number);
    return new Date(year, monthNumber - 1, 1).toLocaleDateString("en-US", { month: "short", year: "numeric" });
}

/** A role's span as the Profile page shows it: "Jan 2022 to Jun 2024", or "Jan 2022 to Present". */
export function formatMonthRange(start: string, end: string | null): string {
    return `${formatMonthYear(start)} to ${end ? formatMonthYear(end) : "Present"}`;
}

/**
 * A "6:30 PM" clock time for a single transcript turn, from an ISO timestamp (InterviewTurn.at).
 * Just hours:minutes — the header already carries the date, so each message row shows only its time.
 */
export function formatTime(iso: string): string {
    return new Date(iso).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
}

/**
 * A timed interview's countdown as "mm:ss", from the milliseconds left. Rounds UP, so the clock reads
 * 00:01 until time is really up, never 00:00 with time still on it.
 * e.g. 899_200 -> "15:00", 61_000 -> "01:01", 0 -> "00:00"
 */
export function formatCountdown(ms: number): string {
    const totalSeconds = Math.ceil(Math.max(ms, 0) / 1000);
    const mm = String(Math.floor(totalSeconds / 60)).padStart(2, "0");
    const ss = String(totalSeconds % 60).padStart(2, "0");
    return `${mm}:${ss}`;
}

/**
 * A scorecard's overall (already round(,2) server-side) as a table cell reads it: always at least one
 * decimal so a whole number shows as "4.0" not "4", but keeping the second decimal when there is one
 * ("4.25"). Matches how the mocks render scores.
 */
export function formatScore(overall: number): string {
    return Number.isInteger(overall) ? overall.toFixed(1) : String(overall);
}

/**
 * The FastAPI `detail` string off a rejected RTK Query call (`{ status, data: { detail } }`), or null
 * when there isn't one (network failure, a 422's list-shaped detail). Lets a form show the server's
 * own reason — "paste the full job description…" — instead of a generic line.
 */
export function errorDetail(e: unknown): string | null {
    const detail = (e as { data?: { detail?: unknown } })?.data?.detail;
    return typeof detail === "string" ? detail : null;
}

/**
 * What the candidate said, off a failed /answer/voice call: the server transcribes first, so a failure
 * after that carries the words as `detail: { message, text }`. "" when there are none (the
 * transcription itself failed, or a network error).
 * e.g. { status: 502, data: { detail: { message: "…", text: "I'd shard by user" } } } -> "I'd shard by user"
 */
export function heardTextFromError(e: unknown): string {
    const detail = (e as { data?: { detail?: { text?: unknown } } })?.data?.detail;
    return typeof detail?.text === "string" ? detail.text : "";
}

/**
 * The two-part name for an interview wherever one is labelled (tables, the resume banner, the detail
 * and session headers): company · round for a job simulation, role · level for a bank interview. The
 * simulation fields are null on a bank interview, which is what picks the fallback.
 */
export function interviewTitle(iv: {
    role: string;
    level: string;
    company?: string | null;
    round?: string | null;
}): [string, string] {
    return iv.company && iv.round ? [iv.company, iv.round] : [iv.role, iv.level];
}

/** Which kind an interview is, from whether it belongs to a job. Never "all" — that's a filter value. */
export function interviewKindOf(iv: { job_id: string | null }): Exclude<InterviewKind, "all"> {
    return iv.job_id ? "job" : "practice";
}

/**
 * A kind filter as GET /api/interviews' tri-state `simulation` param: job -> true (simulations only),
 * practice -> false (bank only), all -> undefined (omitted, so both kinds come back).
 */
export function simulationParam(kind: InterviewKind): boolean | undefined {
    return kind === "all" ? undefined : kind === "job";
}

/**
 * A react-select Option seeded from a filter slug in the URL (e.g. role). Its value is the slug; the
 * label STARTS as the slug (a placeholder) so a form's draft mirrors the applied filter even before the
 * real name is fetched, and the caller swaps in the fetched name once it resolves. Null when there's
 * no slug.
 */
export function optionFromSlug(slug: string | null): SelectOption | null {
    return slug ? { value: slug, label: slug } : null;
}

/**
 * A react-select Option from a {slug, name} lookup row (a role/level as the profile returns it) —
 * value = slug, label = the REAL display name. The label-carrying counterpart to optionFromSlug, for
 * seeding a picker when the name is already in hand. Null when the row is absent (no default set).
 */
export function optionFromItem(item: BasePageItem | null | undefined): SelectOption | null {
    return item ? { value: item.slug, label: item.name } : null;
}

/**
 * The async-paginate `loadOptions` for a picker, built from the endpoint that pulls one page (a lazy RTK
 * Query trigger). Shared by AsyncPaginateSelect and AsyncPaginateMultiSelect so the pagination dance lives
 * in one place. AsyncPaginate calls it with the live search text + current cursor:
 *   1. fetch that page;
 *   2. map rows -> Options and report the next cursor and whether more pages remain (page*size < total);
 *   3. on failure, return a TERMINAL empty page rather than throwing (see the catch).
 */
export function pagedLoadOptions(
    fetchPage: FetchPage,
): LoadOptions<SelectOption, GroupBase<SelectOption>, PageAdditional> {
    return async (search, _loaded, additional) => {
        const page = additional?.page ?? 1;
        try {
            const res = await fetchPage({ q: search, page }).unwrap();
            return {
                options: res.items.map((row) => ({ value: row.slug, label: row.name, badge: row.badge })),
                hasMore: res.page * res.size < res.total,
                additional: { page: page + 1 },
            };
        } catch (e) {
            // loadOptions MUST NOT throw. react-select-async-paginate's error path (see its
            // requestOptions) only flips `isLoading` back to false on a rejected load — it leaves
            // `hasMore` at its previous value, which is `true` for a first load. That keeps the
            // library's "may I request?" gate open, so every subsequent re-render re-fires the fetch.
            // A token refresh makes this pathological: refreshSession() -> onAuthStateChange ->
            // AuthProvider re-renders the tree -> gate is open -> fetch -> 401 -> refresh -> ... a
            // tight retry loop against a failing endpoint (the bug seen intermittently on the pickers).
            //
            // Returning a TERMINAL page instead — no options, hasMore:false, cursor NOT advanced —
            // records a completed load with nothing more to fetch, which closes that gate. The user
            // can retry by changing the search text (a fresh cache key) or reopening the menu later.
            console.error("Failed to load options", e);
            return { options: [], hasMore: false, additional: { page } };
        }
    };
}

/**
 * The 0–3 password strength score + its label for the 3-segment <StrengthMeter> — length, a digit, a
 * symbol/mixed-case bonus. Shared by every place a new password is chosen (signup, reset, the settings
 * password card) so the meter reads identically across them. Purely presentational (never gates submit).
 */
export function passwordStrength(pw: string): { score: number; label: string } {
    if (!pw) return { score: 0, label: "" };
    let score = 0;
    if (pw.length >= 10) score++;
    if (/\d/.test(pw)) score++;
    if (/[^A-Za-z0-9]/.test(pw) || (/[a-z]/.test(pw) && /[A-Z]/.test(pw))) score++;
    return { score, label: ["Too short", "Weak", "Fair", "Strong"][score] };
}

/** The name keys we read out of a Supabase auth `user_metadata` blob. */
export interface UserNameMeta {
    first_name?: string;
    last_name?: string;
    display_name?: string; // written by our signup form + settings Account card
    full_name?: string;    // written by Supabase from an OAuth provider (Google)
    name?: string;         // ditto, some providers only set this one
}

/**
 * The user's display name from Supabase auth `user_metadata`, for the greeting, nav and initials.
 * Our own `display_name` wins (signup / the settings Account card write it); a Google sign-in only
 * carries the provider's `full_name` / `name`, so fall back to those. "" when none is set.
 *
 *   displayNameOf({ display_name: "Ada L" })            -> "Ada L"
 *   displayNameOf({ full_name: "Ada Lovelace" })        -> "Ada Lovelace"
 *   displayNameOf(undefined)                            -> ""
 */
export function displayNameOf(meta?: UserNameMeta | null): string {
    return (meta?.display_name || meta?.full_name || meta?.name || "").trim();
}

/**
 * Whether this user can sign in with a password, i.e. has an "email" identity. A Google-only account
 * has none, so there is no current password to verify in the settings Password card.
 */
export function hasPasswordSignIn(user?: User | null): boolean {
    const providers = (user?.app_metadata?.providers as string[] | undefined) ?? [];
    return providers.includes("email");
}

/**
 * First/last name out of a Supabase auth `user_metadata` blob, for pre-filling the settings name form.
 * Prefers the explicit `first_name`/`last_name` the settings page writes; falls back to SPLITTING the
 * single display name (ours, or a Google `full_name`; see displayNameOf) on the first word -> first
 * name, the rest -> last name, so the form still opens pre-filled. Empty strings when unset.
 */
export function deriveName(meta?: UserNameMeta | null): { firstName: string; lastName: string } {
    if (meta?.first_name || meta?.last_name) {
        return { firstName: meta.first_name ?? "", lastName: meta.last_name ?? "" };
    }
    const display = displayNameOf(meta);
    if (!display) return { firstName: "", lastName: "" };
    const parts = display.split(/\s+/);
    return { firstName: parts[0] ?? "", lastName: parts.slice(1).join(" ") };
}

/**
 * The combined "First Last" display name we keep in sync alongside first_name/last_name (option A):
 * the Supabase dashboard's Display Name column reads user_metadata.display_name, and the app's initials
 * (initialsFrom) + dashboard greeting still read it too. Collapses to just whichever half is present.
 */
export function displayNameFrom(firstName: string, lastName: string): string {
    return `${firstName.trim()} ${lastName.trim()}`.trim();
}

// The mic button copy: STOP submits (the combined stop+send).
export function micLabel(listening: boolean): string {
    return listening ? "Speaking: tap to stop & send" : "Record your answer";
}
