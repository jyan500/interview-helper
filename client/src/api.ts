/**
 * RTK Query API slice — the ONE place HTTP lives in the frontend. SCAFFOLD. Fill in the TODO.
 *
 * RTK Query is the frontend mirror of the "edge adapter" idea: components never fetch()
 * directly, they call auto-generated hooks, and this slice owns the network + caching +
 * loading/error state. You define endpoints ONCE here; RTK Query generates a React hook
 * per endpoint (use<Name>Mutation / use<Name>Query).
 *
 * Endpoints map 1:1 to your FastAPI routes:
 *   POST /api/interview -> startInterview  (worked example below)
 *   POST /api/answer    -> submitAnswer
 *
 * PHASE A RENAME: `session_id` is now `interview_id` everywhere, and POST /api/session is
 * POST /api/interview. The backend reserved the word "session" for a database session, and
 * a wire contract that disagrees with the server's vocabulary is a bug waiting to happen.
 */
import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";
import type { BaseQueryFn, FetchArgs, FetchBaseQueryError } from "@reduxjs/toolkit/query/react";
import { API_BASE_URL, type CodeLanguage } from "./constants";
import { supabase } from "./supabase";

// These types mirror the FastAPI response/request bodies in server/api.py. There's no
// codegen wiring them together, so keep them in sync by hand (small enough for now).
export interface InterviewResponse {
    interview_id: string;
    message: string; // the first interview question
    // Phase G — the interview now asks a FROZEN PLAN, not the whole bank. These describe it:
    // `plan_size` is how many questions it will ask; `default_selection` is true when the candidate
    // had saved no questions for this role+level, so the backend chose a default set (the SPA notes it).
    default_selection?: boolean;
    plan_size?: number;
    // The plan question on the table (never a probe) — the coding panel's problem statement.
    question?: PlanQuestion;
    // A timed interview's limit, which the session's countdown starts from (null = untimed).
    time_limit_seconds?: number | null;
}
// A plan question as the start/answer/resume responses carry it: its slug and full text, and its
// question TYPE's flags: whether it shows the diagram canvas (system design) or the code editor
// (coding). The SPA never checks type slugs. Per question, so a mixed Practice interview switches as
// it goes.
export interface PlanQuestion {
    slug: string;
    text: string;
    has_diagram_canvas: boolean;
    has_code_editor: boolean;
    // A bank coding problem's starter code per editor language (LeetCode's signature, empty body), which the
    // editor opens with: Java and C++ only run when the signature matches the harness's. null for any other question.
    starter_code: Partial<Record<CodeLanguage, string>> | null;
}

// The system-design canvas's wire/storage shape, mirroring DiagramDoc in server/diagram.py (our slim
// shape, not React Flow's toObject()). `kind` is one of DIAGRAM_NODE_KINDS in constants.ts. The server
// validates the caps (nodes/edges/label/notes) and that every edge hits a real node.
export type DiagramNodeKind =
    | "client" | "load_balancer" | "api_gateway" | "service" | "worker" | "database" | "cache" | "queue"
    | "blob_storage" | "cdn" | "search" | "external" | "box" | "circle" | "text";
export interface DiagramNode {
    id: string;
    kind: DiagramNodeKind;
    label: string;
    notes: string;
    x: number;
    y: number;
}
export interface DiagramEdge {
    id: string;
    source: string;
    target: string;
    label: string;
    bidirectional: boolean;
}
export interface DiagramDoc {
    version: 1;
    nodes: DiagramNode[];
    edges: DiagramEdge[];
}
// Phase D — the kickoff now carries the candidate's choices. Both are SLUGS (the DB's
// vocabulary), mirroring StartRequest in server/api.py: `role` = a roles.slug, `seniority` =
// a levels.slug ("mid"). The backend defaults both, but the picker always sends them.
// INTERVIEW SIMULATION — or a saved job's slug + a round_types slug, sent together (the backend
// 400s on one without the other). The job supplies role + level, so the two shapes never mix.
// TIMED INTERVIEW — either shape may carry `time_limit_minutes` (one of TIME_LIMIT_OPTIONS' values),
// frozen on the interview; absent = untimed.
export type StartInterviewRequest = (
    | { role: string; seniority: string }
    | { job: string; round: string }
) & { time_limit_minutes?: number };
// Phase D — the picker's options, from GET /api/roles and GET /api/levels. Each row pairs the
// slug the client sends back with the name it shows the user (see list_roles/list_levels).
// The fields every paginated lookup row shares: the `slug` (the app's outward identifier everywhere —
// what both STARTING an interview and FILTERING the history send back) and the display `name`. The int
// id stays internal to the DB and never crosses the wire. Role/level rows extend this, and a future
// paginated lookup (question types, tags, …) can reuse the same base rather than re-declaring the pair.
export interface BasePageItem {
    slug: string;
    name: string;
}
// A picker row with a short secondary label shown beside its name (e.g. a question's type).
export interface BadgedPageItem extends BasePageItem {
    badge: string;
}
export type RolePageItem = BasePageItem;
export interface LevelPageItem extends BasePageItem {
    rank: number; // entry(1) < mid(2) < senior(3) — the picker renders in this order
}
// The Questions-page filter's type picker rows (GET /api/question-types) — just the {slug, name}
// base, same as a role. The slug is what the filter sends back as `?type=`, the name is the label.
export type QuestionTypePageItem = BasePageItem;
// The server-side pagination envelope, mirroring fastapi-pagination's Page[T] (see api.py's
// Page[RoleOut] / Page[LevelOut] response models). The picker's loadOptions reads `items` for the
// current page and derives "is there another page?" from page/size/total.
export interface Page<T> {
    items: T[];
    total: number;
    page: number;
    size: number;
    pages: number;
}
// The query arg for the paginated option endpoints: an optional search term (`q`) and 1-based
// page. Both optional — omitting them asks for page 1 unfiltered. A type alias (not an interface) so
// it's assignable to the QueryParams bag, letting a QueryParams endpoint's trigger feed a picker.
export type OptionPageQuery = {
    q?: string;
    page?: number;
};
// A generic bag of URL query params, handed to fetchBaseQuery's `params` (which serializes it into
// the query string). Kept generic rather than per-endpoint fields so adding a filter is just another
// key — no signature change. `undefined` values are dropped by the serializer.
export type QueryParams = Record<string, string | number | boolean | undefined>;

// Phase G — a bank question row for the browse UI (GET /api/questions), mirroring QuestionOut in
// server/api.py. NOT a BasePageItem: a question has `text`, not a `name`, and carries display-only
// type/level NAMES plus `selected` — whether it's in THIS user's saved "My questions" set, which
// drives the checkbox. `level_*` are null for an unleveled question.
export interface QuestionItem {
    slug: string;
    title: string; // the short display name a list row leads with
    text: string;
    type_slug: string;
    type_name: string;
    level_slug: string | null;
    level_name: string | null;
    tags: string[];
    selected: boolean;
    is_custom: boolean; // the caller's own question (the only kind they can see), so it can be edited/deleted
    is_claimed: boolean; // saved from a job interview: the caller's, but read-only (delete, no edit)
}
// POST /api/questions and PUT /api/questions/{slug} body — the caller's own practice question. Mirrors
// CustomQuestionBody in server/api.py. `grading_notes` "" = no guidance (the grading guide is written
// from the question alone).
export interface CustomQuestionRequest {
    title: string;
    text: string;
    type: string; // question type slug
    level: string; // level slug
    roles: string[]; // role slugs, at least one
    grading_notes: string;
}
// GET /api/questions/{slug} — the edit form's detail. Slugs + names, so the pickers can show labels.
export interface CustomQuestionDetail {
    slug: string;
    title: string;
    text: string;
    type_slug: string;
    type_name: string;
    level_slug: string;
    level_name: string;
    roles: BasePageItem[];
    grading_notes: string | null;
    is_claimed: boolean; // saved from a job interview: read-only, the backend refuses an edit
}
// PUT /api/profile/questions body — a bulk "My questions" edit, committed in one batch (the SPA sends
// a table's selected rows when its action is applied). Mirrors SaveQuestionsRequest in api.py.
export interface SaveQuestionsRequest {
    add: string[]; // question slugs to save
    remove: string[]; // question slugs to unsave
}
export interface AnswerResponse {
    message: string; // feedback + the next question
    prompt?: string; // the question alone (no reaction): voice mode's headline
    // the remark spoken BEFORE the prompt (follow-up / advance / end only). `message` starts with it.
    reaction?: string;
    done?: boolean; // true once the client-driven loop exhausts the question bank
    question?: PlanQuestion; // present only when the turn ADVANCED to the next plan question
}
// Everything a candidate turn sends besides its text (TurnFields in server/routers/interviews.py).
export interface TurnFields {
    // A coding round's editor contents + language, appended server-side as a fenced block.
    code?: string;
    language?: string;
    // A system-design question's canvas, stored on the open turn. Sent on ANY change (layout included,
    // so positions persist); the server re-reads it to the interviewer only when the design changed.
    diagram?: DiagramDoc;
    // A timed interview's clock: how long this turn was the candidate's (see useTurnCountdown).
    turn_ms?: number;
}
// One typed candidate turn, as /answer and /interviews/{id}/final-answer both take it (AnswerBody).
// The interview_id is in the body for /answer and in the path for final-answer.
export interface AnswerRequest extends TurnFields {
    interview_id: string;
    text: string;
}
// One SPOKEN turn for /answer/voice: the recording instead of the text, which the server transcribes
// in the same request. Sent as multipart (the endpoint builds the FormData).
export interface VoiceAnswerRequest {
    interview_id: string;
    audio: Blob;
    filename: string; // its extension must match the recording's container (see filenameFor)
    fields: TurnFields;
}
// The /answer/voice response: what the candidate said, and the interviewer's reply. `reply` is null
// for a silent recording (nothing said, nothing else changed): no turn was taken.
// A failure after transcription carries the words too, as `detail: { message, text }`.
export interface VoiceAnswerResponse {
    text: string;
    reply: AnswerResponse | null;
}

// INTERVIEW SIMULATION — a round FORMAT a job can be simulated in (GET /api/round-types), mirroring
// RoundTypeOut. The workspace and the voice mode aren't round flags: each PlanQuestion's type says.
export interface RoundTypeItem extends BasePageItem {
    description: string;
}
// A saved job as listed (GET /api/jobs), mirroring JobOut. role/level carry the SLUG (edit pickers)
// and the NAME (display). JobDetail adds the long fields the list never shows.
export interface JobItem {
    job_id: string;
    company: string;
    title: string;
    role: string;
    role_name: string;
    level: string;
    level_name: string;
    created_at: string; // ISO timestamp
}
export interface JobDetail extends JobItem {
    summary: string; // the extractor's short summary of the posting
    description: string; // the raw pasted job description
}
// PATCH /api/jobs/{id} — correcting the extractor. All optional: an omitted field is left alone.
export interface JobUpdate {
    company?: string;
    title?: string;
    role?: string;
    level?: string;
}
// The display fields a simulation interview carries (all null for a bank interview): the job's slug
// + company and the round's NAME. Shared by the list card, the detail view and the resume payload.
export interface SimulationFields {
    job_id: string | null;
    company: string | null;
    round: string | null;
}

// Phase 5 — the scorecard shapes. These mirror server/grading.py's Pydantic models plus
// the assembly in api.py's /api/scorecard. Keep them in sync by hand (no codegen).
export interface DimensionScore {
    dimension: string;
    score: number; // 1-5
    note: string;
}
export interface AnswerGrade {
    question_id: string;
    question_title: string;
    question_text: string;
    kind: string; // the question type's name ("Coding"): its rubric scored this answer
    dimension_scores: DimensionScore[];
    strength: string;
    gap: string;
    improvement: string;
}
// One question KIND's dimension averages. Each kind is graded on its own question type's rubric, so a
// mixed Practice interview has one of these per kind (a one-kind interview has exactly one).
export interface KindAverages {
    kind: string; // "Coding"
    dimension_averages: Record<string, number>; // dimension name -> average score
}
export interface Scorecard {
    interview_id: string;
    role: string;
    answers: AnswerGrade[];
    kind_averages: KindAverages[]; // in first-asked order
    overall: number; // mean of each graded answer's own mean, so every question weighs the same
}
export interface ScorecardRequest {
    interview_id: string;
    role?: string;
}

// Phase C — the History shapes. These mirror GET /api/interviews and GET /api/interviews/{id}
// in server/api.py. `InterviewSummary` is the LIST card (no transcript — that's the detail
// view's job); `overall` is null until the interview has been graded.
export interface InterviewSummary extends SimulationFields {
    interview_id: string;
    role: string; // human-readable name ("Backend Engineer")
    level: string; // human-readable name ("Mid level")
    created_at: string; // ISO timestamp
    done: boolean;
    overall: number | null; // the grade, or null if never scored
}
// The fields every turn carries regardless of who's reading it — the exchange minus its answer.
// InterviewTurn and ResumeTurn share these and differ ONLY in the `answer` type (see each).
export interface TurnBase {
    question_id: string; // slug under "question_id", exactly as stored
    question_text: string; // the exact prompt shown (bank question or follow-up probe)
    at: string; // ISO timestamp
}
// One recorded answer, as get_interview returns it. `answer` is nullable here because this
// transcript INCLUDES the open turn (presented, not yet answered) — null marks it.
export interface InterviewTurn extends TurnBase {
    answer: string | null; // null = the open turn (presented, not yet answered)
}
// The detail view's payload: transcript + the persisted grade (null until graded, or until the
// backend's get_scorecard read-back is implemented). The scorecard is the SAME `Scorecard` shape
// a live grade uses, so the detail view renders it unchanged.
export interface InterviewDetail extends SimulationFields {
    interview_id: string;
    role: string; // human-readable name ("Backend Engineer") — for the detail header
    level: string; // human-readable name ("Entry level") — for the detail header
    created_at: string; // ISO timestamp — the header date
    turns: InterviewTurn[];
    summary: string | null;
    scorecard: Scorecard | null;
    // a job interview's question slugs the caller has saved to "My questions"; [] for a practice one
    saved_question_ids: string[];
    // the ones "Save to My questions" applies to: generated questions, not a coding round's bank problems
    savable_question_ids: string[];
}

// Resume — GET /api/interviews/{id}/resume (mirrors load_resume_payload in tools/interview.py).
// Same shared fields as InterviewTurn, but `answer` is a plain string, NOT nullable: the resume
// payload lists only COMPLETED exchanges and splits the open turn out into `current_question`.
export interface ResumeTurn extends TurnBase {
    answer: string;
    diagram_updated: boolean; // this turn changed the design on the canvas (not just its layout)
}
// What SessionPage needs to redraw an in-progress interview and keep answering: the transcript so
// far (`turns`), the question currently on the table (`current_question` = the open turn's prompt),
// and human-readable role/level for the header. The backend only returns this while the interview
// is the user's SINGLE most-recent one and still unfinished (else 409) — starting a newer interview
// retires this one for good.
export interface ResumePayload extends SimulationFields {
    interview_id: string;
    role: string; // human-readable name ("Backend Engineer")
    level: string; // human-readable name ("Mid level")
    turns: ResumeTurn[];
    current_question: string | null;
    question: PlanQuestion | null; // the PARENT plan question on the table, even mid-probe (its flags pick the workspace + voice mode)
    diagram: DiagramDoc | null; // that question's latest diagram (reseeds the canvas), or null
    time_limit_seconds: number | null; // a timed interview's limit (null = untimed)
    time_used_ms: number; // the candidate-turn time already spent against it
}

// The dashboard signal panel (GET /api/dashboard) — aggregates over the user's graded interviews,
// Practice and Job alike, scoped to ONE question kind (each answer is graded on its question type's
// rubric) and optionally one job. Mirrors get_dashboard in tools/interview.py; keep in sync by hand.
// `question_type`/`question_type_name` echo the EFFECTIVE kind the backend resolved (the picker's
// value, else the most-recently-graded answer's kind, else null when nothing is graded yet) so the
// picker can seed its label without a second lookup. `job`/`job_name` echo the job filter ("company ·
// title"), null when unfiltered. All scores are on the app's 1-5 scale.
//
// The three time windows the panel can aggregate over — the client's window control sends one and
// the response echoes the effective `period` back. Mirrors DASHBOARD_PERIODS in tools/interview.py.
export type DashboardPeriod = "week" | "month" | "year";
export interface Readiness {
    series: number[]; // per graded interview in the window, its answers of this kind, oldest -> newest
    latest: number | null; // the newest point, or null with no graded interviews in the window
    average: number | null; // mean of the series across the window; null when it's empty
    delta: number | null; // latest - earliest across the window; null with < 2 points
    count: number; // how many graded interviews back this
}
export interface SkillScore {
    dimension: string; // rubric dimension name ("Tradeoff reasoning")
    average: number; // 1-5, averaged across this kind's graded answers in the window
}
export interface DashboardData {
    question_type: string | null; // effective kind slug, or null when the user has nothing graded
    question_type_name: string | null; // its display name, for seeding the picker's label
    job: string | null; // the job filter's slug, or null = across every job
    job_name: string | null; // "company · title" of that job
    period: DashboardPeriod; // the window actually applied
    readiness: Readiness;
    skill_breakdown: SkillScore[];
    work_on_next: string[]; // recent improvement lines, newest first
}
// The query arg: the picked question-type slug (omit to let the backend pick the most recent), an
// optional job slug (omit = every interview), and the time window (omit to let the backend default it).
export interface DashboardQuery {
    question_type?: string;
    job?: string;
    period?: DashboardPeriod;
}

// GET /api/profile — the user's default role/level (each slug + name, or null if unset), for the
// kickoff form's pre-fill. Mirrors get_profile.
export interface ProfileData {
    display_name: string | null;
    avatar_url: string | null; // the profile picture's public URL, or null => render initials
    role: BasePageItem | null; // the default role as {slug, name}
    level: BasePageItem | null; // the default level as {slug, name}
    onboarding_dismissed: boolean; // the dashboard's "Getting started" checklist shows while false
}
// PATCH /api/profile — set the default, and/or hide (true) / restore (false) the "Getting started"
// checklist. All optional; omit one to leave it unchanged.
export interface ProfileUpdate {
    role?: string;
    level?: string;
    onboarding_dismissed?: boolean;
}

// THE CANDIDATE'S BACKGROUND (the Profile page) — mirrors tools/background.py. The *Base shapes are the
// request bodies (POST, and the full-replace PUT /{slug}); the row adds the slug the server minted.
// Months travel as "YYYY-MM"; `end: null` means a current role.
// ExperienceShape is what a saved role and a resume-imported one share; they differ on `start`.
interface ExperienceShape {
    title: string;
    company: string;
    end: string | null;
    description: string;
}
export interface ExperienceBase extends ExperienceShape {
    start: string;
}
export interface Experience extends ExperienceBase {
    slug: string;
}
export interface ProjectBase {
    name: string;
    url: string | null;
    description: string;
}
export interface Project extends ProjectBase {
    slug: string;
}
// A skill from the curated vocab (GET /api/skills, GET /api/profile/skills) — just {slug, name}.
export type SkillItem = BasePageItem;

// The resume import (POST /api/profile/resume/parse, a multipart FormData upload like /transcribe):
// SUGGESTIONS to review, not saved rows, so no slugs. A role's dates may be missing (null), so a null
// `end` doesn't alone mean "current" here: `current` says that. Skills are already vocab entries.
export interface ImportedExperience extends ExperienceShape {
    start: string | null;
    current: boolean;
}
export type ImportedProject = ProjectBase;
export interface ResumeParseResponse {
    experiences: ImportedExperience[];
    projects: ImportedProject[];
    skills: SkillItem[];
}

// Phase 5 robust STT — the /api/transcribe response. The REQUEST is a FormData (the recorded
// audio blob), not a JSON body, so there's no matching request interface: fetchBaseQuery detects
// a FormData body, leaves it un-stringified, and lets the browser set the multipart Content-Type.
export interface TranscribeResponse {
    text: string;
}

// Phase F neural TTS — the /api/tts request. Only `text` is sent. The RESPONSE is streamed audio, not
// JSON: `onChunk` gets each piece of raw PCM as it arrives (see the `tts` endpoint below).
export interface TtsRequest {
    text: string;
    onChunk: (bytes: Uint8Array) => void;
}

// ===========================================================================
// PHASE B — THE JWT, ATTACHED IN ONE PLACE.
//
// `prepareHeaders` runs before EVERY request this slice makes, so authentication is wired
// once here instead of being remembered at four call sites. It's the frontend mirror of
// `Depends(require_user)` on the backend: one declaration, applied to everything. Nothing in
// App.tsx changes — components keep calling the same hooks and never learn that requests are
// now signed.
//
// WHY ASK supabase-js EVERY TIME rather than caching the token in Redux (or in a variable up
// here): access tokens expire in about an hour, and supabase-js rotates them in the
// background. `getSession()` hands back the CURRENT one, refreshing first if it has expired.
// A cached copy is a 401 waiting to happen an hour into a long interview — the "never copy
// the token" rule from auth/AuthProvider.tsx, in the one place it would actually bite. This
// is a local read (memory / localStorage), not a network call, so awaiting it per request
// costs nothing.
//
// NO `Content-Type` HERE, deliberately: fetchBaseQuery sets `application/json` for plain
// object bodies on its own, AND leaves it off for the FormData that /api/transcribe sends —
// only the browser knows the multipart boundary string. Setting it globally would break
// audio uploads with a baffling 422 from FastAPI.
// ===========================================================================
const rawBaseQuery = fetchBaseQuery({
    // FULL origin, not a relative path, because we use CORS (not a Vite proxy). This is the
    // one concrete consequence of that decision — see vite.config.ts. Shared with voice/speech.ts
    // via constants.ts (sourced from client/.env) so the backend origin is written down once.
    baseUrl: API_BASE_URL,
    prepareHeaders: async (headers) => {
        const { data } = await supabase.auth.getSession()
        const token = data.session?.access_token
        if (token) headers.set("Authorization", `Bearer ${token}`)
        return headers;
    },
});

// ===========================================================================
// SCAFFOLD — SURVIVING A DEAD TOKEN MID-INTERVIEW.
//
// FIRST, WHAT THIS IS *NOT* FOR. Ordinary expiry is already handled twice over and never
// reaches this code: supabase-js refreshes on a background timer while the tab is open, and
// `getSession()` above refreshes on demand if the token is stale. A three-hour interview
// sails through both. This wrapper exists for the case where the REFRESH ITSELF FAILS —
// laptop asleep past the session's inactivity window, refresh token revoked by a password
// change or a sign-out in another tab, offline at the wrong moment. The credential is
// genuinely gone, and no retry conjures it back.
//
// SO WHY WRAP AT ALL? Because the alternative is silent breakage: every button 401s, the UI
// shows nothing in particular, and the candidate keeps typing into a form that will never
// submit. A wrapper turns "quietly broken forever" into "one honest retry, then a login
// screen" — which is the whole difference in how this feels to use.
//
// WHY IT CAN'T LIVE IN prepareHeaders: headers go out hopeful. The only way to learn a token
// is no longer accepted is to send it and read the answer. Requests can only be fixed on the
// way back, which is exactly what a baseQuery wrapper gets to see.
//
// WHAT SURVIVES REGARDLESS — the payoff for Phase A: the interview itself is a Postgres row.
// Signing out loses the SCREEN, not the interview; `message_history`, `current_question_id`
// and the probe budget are all still sitting in `interviews`. Reattaching a returning user to
// it needs Phase C's GET /api/sessions/{id}, which is why "resume" isn't in scope here — but
// nothing is destroyed in the meantime, and that was a deliberate design choice, not luck.
//
//   1. let result = await rawBaseQuery(args, api, extraOptions);
//   2. if (result.error?.status !== 401) return result;      // the overwhelmingly common path
//   3. otherwise force the issue:
//          const { data, error } = await supabase.auth.refreshSession();
//      - SUCCESS (no error and data.session) -> retry ONCE:
//            result = await rawBaseQuery(args, api, extraOptions);
//        Once, not in a loop. If a freshly minted token is also refused, the problem isn't
//        the token, and a retry loop against your own API is a self-inflicted outage.
//      - FAILURE -> `await supabase.auth.signOut();` and fall through, returning the 401.
//        Note you do NOT navigate here: signOut fires onAuthStateChange, AuthProvider's
//        mirror goes null, <ProtectedRoute> re-renders and redirects. This module has no
//        business knowing routes exist — the same one-owner rule as the mirror itself.
//   4. return result;
//
// ONE SUBTLETY WORTH KNOWING (not worth building today): if three requests are in flight and
// all three 401, all three call refreshSession. supabase-js serializes refreshes internally,
// so this is safe here — but the canonical RTK Query version of this pattern guards it with a
// mutex, and that's why. If you ever swap in an auth library without that lock, the three
// refreshes race to rotate one refresh token and two of them lose.
// ===========================================================================
const baseQueryWithReauth: BaseQueryFn<
    string | FetchArgs,          // what an endpoint's `query()` returns
    unknown,                     // the success payload (per-endpoint, so unknown here)
    FetchBaseQueryError          // the error shape RTK Query hands your components
> = async (args, api, extraOptions) => {
    let result = await rawBaseQuery(args, api, extraOptions);
    if (result.error?.status !== 401){
        return result
    }
    const { data, error } = await supabase.auth.refreshSession()
    if (!error && data.session){
        result = await rawBaseQuery(args, api, extraOptions)
        // The refresh minted a fresh token but the server STILL rejects it — the credential
        // isn't the problem, and there's nothing left to retry. Sign out rather than return
        // the 401: without this the mirror stays non-null, <ProtectedRoute> never redirects,
        // and every subsequent request repeats this dance — the "logged in but everything
        // 401s until I manually log out" phase. signOut fires onAuthStateChange -> redirect.
        if (result.error?.status === 401){
            await supabase.auth.signOut()
        }
    }
    else {
        await supabase.auth.signOut()
    }
    return result
};

// A page of jobs as picker rows: a job has no `name`, so its label is "company · title" and its slug
// is the job_id (which IS the job's slug). Shared by the two job-picker endpoints below.
function jobOptionsPage(res: Page<JobItem>): Page<BasePageItem> {
    return {
        ...res,
        items: res.items.map((job) => ({ slug: job.job_id, name: `${job.company} · ${job.title}` })),
    };
}

export const interviewApi = createApi({
    reducerPath: "interviewApi",
    baseQuery: baseQueryWithReauth,
    // One cache tag: the user's interview LIST. The resume banner reads it to find the most-recent
    // unfinished interview, so the writes that change which interview that is — starting a new one,
    // answering (bumps updated_at / can finish it), grading — invalidate it so the banner recomputes
    // without a manual refresh.
    // "Interviews" — the user's interview list (see above). "Dashboard" — the signal panel's
    // aggregates + its graded-job picker list: a new grade changes both, so getScorecard
    // invalidates it. "Profile" — the user's default role/level, invalidated when they set it.
    // "Questions" — the bank list + the user's saved set. getQuestions provides it; saveQuestions
    // invalidates it, so committing a "My questions" edit re-syncs both of the Questions page's
    // tables with no manual refetch.
    // "Jobs" — the saved job descriptions (list + detail); every job write invalidates it.
    // "Experiences" / "Projects" / "Skills" — the Profile page's background lists, each invalidated by
    // its own writes.
    tagTypes: ["Interviews", "Dashboard", "Profile", "Questions", "Jobs", "Experiences", "Projects", "Skills"],
    endpoints: (builder) => ({
        // It's a MUTATION, not a query. Even though it "gets" the first question, the POST
        // CREATES server-side state — a row in `interviews` (a side effect). Rule of thumb:
        // queries = cacheable reads (GET), mutations = writes/actions (POST/PUT/DELETE). Same
        // tools-vs-resources instinct as the MCP server, one layer up.
        // Phase D — the second type param went from `void` to StartInterviewRequest: the
        // mutation now takes the picked {role, seniority} and sends it as the POST body, so the
        // trigger is called `startInterview({ role, seniority })` instead of `startInterview()`.
        startInterview: builder.mutation<InterviewResponse, StartInterviewRequest>({
            query: (body) => ({ url: "/interview", method: "POST", body }),
            // a new interview becomes the user's most recent one — the previously resumable
            // interview is retired for good, so the banner must recompute.
            invalidatesTags: ["Interviews"],
        }),
        submitAnswer: builder.mutation<AnswerResponse, AnswerRequest>({
            query: (body) => ({ url: "/answer", method: "POST", body }),
            // each answer bumps updated_at (list order) and the final one flips `done` — both change
            // what the banner surfaces.
            invalidatesTags: ["Interviews"],
        }),
        // A spoken turn in ONE request: the server transcribes the recording and runs the same turn as
        // submitAnswer (loading the interview while STT runs). The fields go as one JSON form field.
        submitVoiceAnswer: builder.mutation<VoiceAnswerResponse, VoiceAnswerRequest>({
            query: ({ interview_id, audio, filename, fields }) => {
                const body = new FormData();
                body.append("interview_id", interview_id);
                body.append("fields", JSON.stringify(fields));
                body.append("audio", audio, filename);
                return { url: "/answer/voice", method: "POST", body };
            },
            invalidatesTags: ["Interviews"],
        }),
        // A TIMED interview's last word: when the clock runs out mid-answer, record what the candidate
        // had and end the interview (no interviewer reply, no LLM call). The scorecard follows.
        submitFinalAnswer: builder.mutation<{ done: boolean }, AnswerRequest>({
            query: ({ interview_id, ...body }) => ({
                url: `/interviews/${interview_id}/final-answer`,
                method: "POST",
                body,
            }),
            invalidatesTags: ["Interviews"],
        }),
        // Phase 5 — grade the whole interview. A mutation (not a query): it's a POST that
        // kicks off server-side grading work, same instinct as startInterview/submitAnswer.
        getScorecard: builder.mutation<Scorecard, ScorecardRequest>({
            query: (body) => ({ url: "/scorecard", method: "POST", body }),
            // grading changes both the list order (overall) AND every dashboard aggregate (a new
            // graded simulation shifts readiness, the skill averages, and can add a job to the picker).
            invalidatesTags: ["Interviews", "Dashboard"],
        }),
        // Phase 5 robust STT — transcribe one recorded utterance via /api/transcribe (OpenAI
        // gpt-transcribe). A mutation: it's a POST with a side effect (an API call), same instinct as the
        // others. The arg is the FormData holding the audio blob; fetchBaseQuery ships it as-is.
        // Only a timed interview's last answer uses it now; normal voice turns go to submitVoiceAnswer.
        transcribe: builder.mutation<TranscribeResponse, FormData>({
            query: (body) => ({ url: "/transcribe", method: "POST", body }),
        }),
        // Phase F neural TTS — synthesize one interviewer line via /api/tts. A mutation (POST with a side
        // effect), same instinct as transcribe, and its OUTPUT-seam mirror. The audio is STREAMED:
        //   - fetchBaseQuery only resolves once the whole body is in, but it hands responseHandler the live
        //     Response right away, so the pieces are read there and passed to onChunk. The mutation
        //     resolving just means "no more audio".
        //   - An error response is JSON, never audio, so it's returned as the error and onChunk isn't called.
        // Auth, the 401 retry and abort() work as for every other endpoint: the win over a raw fetch.
        tts: builder.mutation<null, TtsRequest>({
            query: ({ text, onChunk }) => ({
                url: "/tts",
                method: "POST",
                body: { text },
                responseHandler: async (response) => {
                    if (!response.ok || !response.body) return response.text();
                    const reader = response.body.getReader();
                    while (true) {
                        const { done, value } = await reader.read();
                        if (done) return null;
                        onChunk(value);
                    }
                },
            }),
        }),
        getMyInterviews: builder.query<Page<InterviewSummary>, QueryParams | void>({
            query: (params) => ({ url: "/interviews", params: params || {} }),
            providesTags: ["Interviews"],
        }),
        getInterviewDetail: builder.query<InterviewDetail, string>({
            query: (interviewId) => `/interviews/${interviewId}`,
            // so claimInterviewQuestion's invalidation re-reads `saved_question_ids`
            providesTags: ["Interviews"],
        }),
        // "Save to My questions" for a question a job interview asked: the generated question MOVES to
        // the caller as a read-only question of theirs (no LLM call; re-saving returns the same one).
        // Invalidates the detail (its saved list) and "Questions" (the Questions page shows it).
        claimInterviewQuestion: builder.mutation<QuestionItem, { interviewId: string; slug: string }>({
            query: ({ interviewId, slug }) => ({
                url: `/interviews/${interviewId}/questions/${encodeURIComponent(slug)}/claim`,
                method: "POST",
            }),
            invalidatesTags: ["Interviews", "Questions"],
        }),
        // Resume — hydrate an in-progress interview: transcript so far + the question on the table.
        // A QUERY (cacheable GET, no side effect); the arg is the slug. LAZY-triggered from
        // SessionPage's seed effect (like the fresh-start path, it fires imperatively, not on mount).
        // The backend 409s unless this is the most recent unfinished interview — see resume_interview.
        getResume: builder.query<ResumePayload, string>({
            query: (interviewId) => `/interviews/${interviewId}/resume`,
        }),
        getRoles: builder.query<Page<RolePageItem>, OptionPageQuery>({
            query: ({ q = "", page = 1 }) => `/roles?q=${encodeURIComponent(q)}&page=${page}`,
        }),
        getLevels: builder.query<Page<LevelPageItem>, OptionPageQuery>({
            query: ({ q = "", page = 1 }) => `/levels?q=${encodeURIComponent(q)}&page=${page}`,
        }),
        getRole: builder.query<RolePageItem, string>({
            query: (slug) => `/roles/${encodeURIComponent(slug)}`,
        }),
        // The dashboard signal panel — kind-, job- and window-scoped aggregates over graded interviews.
        // A QUERY (cacheable GET); omit `question_type`/`job`/`period` to let the backend pick the most
        // recent kind, span every interview, and default the window. Tagged "Dashboard" so a new grade
        // refetches it.
        getDashboard: builder.query<DashboardData, DashboardQuery | void>({
            query: (arg) => ({ url: "/dashboard", params: (arg as DashboardQuery) ?? {} }),
            providesTags: ["Dashboard"],
        }),
        // Job pickers — GET /api/jobs reshaped into the {slug, name} rows the async-paginate select
        // reads (see jobOptionsPage). getJobOptions is every job, ALPHABETICAL (`sort=name` — the
        // dashboard's simulation kickoff, where you scan for a company by name); getGradedJobOptions
        // only those with a GRADED simulation (the signal panel's filter, where a job with nothing
        // graded would be a dead option) — also tagged "Dashboard", since a new grade can add one.
        getJobOptions: builder.query<Page<BasePageItem>, OptionPageQuery>({
            query: ({ q = "", page = 1 }) => ({ url: "/jobs", params: { q, page, sort: "name" } }),
            transformResponse: jobOptionsPage,
            providesTags: ["Jobs"],
        }),
        getGradedJobOptions: builder.query<Page<BasePageItem>, OptionPageQuery>({
            query: ({ q = "", page = 1 }) => ({ url: "/jobs", params: { q, page, graded: true } }),
            transformResponse: jobOptionsPage,
            providesTags: ["Jobs", "Dashboard"],
        }),
        // The user's default role/level — seeds the kickoff form pre-fill and the panel's first role.
        getProfile: builder.query<ProfileData, void>({
            query: () => "/profile",
            providesTags: ["Profile"],
        }),
        // Set the default (the "Set as default" control). A mutation (PATCH); invalidates the profile
        // so the pre-fill reflects the new default on next read. (The signal panel no longer reads the
        // default — it's round-scoped over simulations — so "Dashboard" isn't invalidated here.)
        updateProfile: builder.mutation<{ ok: boolean }, ProfileUpdate>({
            query: (body) => ({ url: "/profile", method: "PATCH", body }),
            invalidatesTags: ["Profile"],
        }),
        // Set/replace the profile PICTURE. The file itself is uploaded client-direct to Supabase
        // Storage (see profile/AvatarCard); this only stores the resulting public URL. PUT because the
        // avatar is a singleton sub-resource — idempotent whether it's the first upload or a replace.
        // Invalidates Profile so every avatar on screen (nav, session) re-reads the new URL at once.
        setAvatar: builder.mutation<{ ok: boolean }, string>({
            query: (avatar_url) => ({ url: "/profile/avatar", method: "PUT", body: { avatar_url } }),
            invalidatesTags: ["Profile"],
        }),
        // Remove the profile picture (fall back to initials). DELETE the sub-resource; same tag
        // invalidation so the initials reappear everywhere without a manual refetch.
        deleteAvatar: builder.mutation<{ ok: boolean }, void>({
            query: () => ({ url: "/profile/avatar", method: "DELETE" }),
            invalidatesTags: ["Profile"],
        }),
        // THE CANDIDATE'S BACKGROUND — roles and projects are small owner-scoped lists (capped server-side),
        // so each is one unpaginated GET. Edits are a full-replace PUT, never a PATCH: a null `end`/`url`
        // MEANS "current role"/"no link", so it can't also mean "leave alone".
        getExperiences: builder.query<Experience[], void>({
            query: () => "/profile/experiences",
            providesTags: ["Experiences"],
        }),
        createExperience: builder.mutation<Experience, ExperienceBase>({
            query: (body) => ({ url: "/profile/experiences", method: "POST", body }),
            invalidatesTags: ["Experiences"],
        }),
        updateExperience: builder.mutation<Experience, { slug: string; body: ExperienceBase }>({
            query: ({ slug, body }) => ({
                url: `/profile/experiences/${encodeURIComponent(slug)}`,
                method: "PUT",
                body,
            }),
            invalidatesTags: ["Experiences"],
        }),
        deleteExperience: builder.mutation<{ ok: boolean }, string>({
            query: (slug) => ({ url: `/profile/experiences/${encodeURIComponent(slug)}`, method: "DELETE" }),
            invalidatesTags: ["Experiences"],
        }),
        getProjects: builder.query<Project[], void>({
            query: () => "/profile/projects",
            providesTags: ["Projects"],
        }),
        createProject: builder.mutation<Project, ProjectBase>({
            query: (body) => ({ url: "/profile/projects", method: "POST", body }),
            invalidatesTags: ["Projects"],
        }),
        updateProject: builder.mutation<Project, { slug: string; body: ProjectBase }>({
            query: ({ slug, body }) => ({
                url: `/profile/projects/${encodeURIComponent(slug)}`,
                method: "PUT",
                body,
            }),
            invalidatesTags: ["Projects"],
        }),
        deleteProject: builder.mutation<{ ok: boolean }, string>({
            query: (slug) => ({ url: `/profile/projects/${encodeURIComponent(slug)}`, method: "DELETE" }),
            invalidatesTags: ["Projects"],
        }),
        // The candidate's skills, and the curated vocab the picker pages through. Saving REPLACES the
        // whole selection (a list of vocab slugs) in one PUT.
        getProfileSkills: builder.query<SkillItem[], void>({
            query: () => "/profile/skills",
            providesTags: ["Skills"],
        }),
        saveProfileSkills: builder.mutation<SkillItem[], string[]>({
            query: (skills) => ({ url: "/profile/skills", method: "PUT", body: { skills } }),
            invalidatesTags: ["Skills"],
        }),
        getSkills: builder.query<Page<SkillItem>, OptionPageQuery>({
            query: ({ q = "", page = 1 }) => `/skills?q=${encodeURIComponent(q)}&page=${page}`,
        }),
        // Read an uploaded resume (FormData, field "file") into roles/projects/skills to PRE-FILL the
        // Profile page. A mutation (a paid POST), and it invalidates nothing: nothing is saved until the
        // candidate reviews and adds the entries through the endpoints above.
        parseResumeFile: builder.mutation<ResumeParseResponse, FormData>({
            query: (body) => ({ url: "/profile/resume/parse", method: "POST", body }),
        }),
        getLevel: builder.query<LevelPageItem, string>({
            query: (slug) => `/levels/${encodeURIComponent(slug)}`,
        }),
        // The Questions-page filter's type options — paginated + searchable, same contract and
        // async-paginate wiring as getRoles/getLevels (feeds an AsyncPaginateSelect { q, page }).
        getQuestionTypes: builder.query<Page<QuestionTypePageItem>, OptionPageQuery>({
            query: ({ q = "", page = 1 }) =>
                `/question-types?q=${encodeURIComponent(q)}&page=${page}`,
        }),
        // Resolve ONE question type by slug — the type counterpart of getRole/getLevel, used to hydrate
        // the filter picker's label from the slug carried in the URL.
        getQuestionType: builder.query<QuestionTypePageItem, string>({
            query: (slug) => `/question-types/${encodeURIComponent(slug)}`,
        }),
        // Phase G — a page of bank questions for the browse UI. A QUERY (cacheable GET). The generic
        // `QueryParams` bag carries role/level/q/saved/page/size (server-side filtered); `saved` is
        // tri-state — true = the user's saved set, false = everything NOT saved, omitted = the whole
        // bank. Tagged "Questions" so a saveQuestions commit refetches every mounted questions list.
        getQuestions: builder.query<Page<QuestionItem>, QueryParams>({
            query: (params) => ({ url: "/questions", params }),
            providesTags: ["Questions"],
        }),
        // Commit a bulk "My questions" edit (add/remove slugs) in one batch. A mutation (PUT);
        // invalidates "Questions" so the `selected` flags + the "My questions" list re-read at once.
        saveQuestions: builder.mutation<{ ok: boolean; added: number; removed: number }, SaveQuestionsRequest>({
            query: (body) => ({ url: "/profile/questions", method: "PUT", body }),
            invalidatesTags: ["Questions"],
        }),
        // The caller's OWN questions. Create and update can make a paid LLM call (the grading guide), so
        // they take a few seconds. All three writes invalidate "Questions", so both Questions-page tables
        // and the edit form's detail re-read.
        getCustomQuestion: builder.query<CustomQuestionDetail, string>({
            query: (slug) => `/questions/${encodeURIComponent(slug)}`,
            providesTags: ["Questions"],
        }),
        // The create form's "start from one of your questions" picker: the caller's own questions across
        // EVERY role (no `role` param), reshaped into picker rows: the title as the label, the type as a badge.
        getOwnQuestionOptions: builder.query<Page<BadgedPageItem>, OptionPageQuery>({
            query: ({ q = "", page = 1 }) => ({ url: "/questions", params: { q, page, authored: true } }),
            transformResponse: (res: Page<QuestionItem>) => ({
                ...res,
                items: res.items.map((question) => ({
                    slug: question.slug,
                    name: question.title,
                    badge: question.type_name,
                })),
            }),
            providesTags: ["Questions"],
        }),
        createCustomQuestion: builder.mutation<QuestionItem, CustomQuestionRequest>({
            query: (body) => ({ url: "/questions", method: "POST", body }),
            invalidatesTags: ["Questions"],
        }),
        updateCustomQuestion: builder.mutation<QuestionItem, { slug: string; body: CustomQuestionRequest }>({
            query: ({ slug, body }) => ({ url: `/questions/${encodeURIComponent(slug)}`, method: "PUT", body }),
            invalidatesTags: ["Questions"],
        }),
        // A soft delete server-side: past interviews that asked it still show it.
        deleteCustomQuestion: builder.mutation<{ ok: boolean }, string>({
            query: (slug) => ({ url: `/questions/${encodeURIComponent(slug)}`, method: "DELETE" }),
            invalidatesTags: ["Questions"],
        }),
        // INTERVIEW SIMULATION — the round formats (the Job page's round cards). Only a handful exist,
        // so one page covers them; the QueryParams bag leaves room for q/page if that ever changes.
        getRoundTypes: builder.query<Page<RoundTypeItem>, QueryParams | void>({
            query: (params) => ({ url: "/round-types", params: params || {} }),
        }),
        // The caller's saved jobs, newest first. `q` matches company or title server-side.
        getJobs: builder.query<Page<JobItem>, QueryParams | void>({
            query: (params) => ({ url: "/jobs", params: params || {} }),
            providesTags: ["Jobs"],
        }),
        getJob: builder.query<JobDetail, string>({
            query: (jobId) => `/jobs/${encodeURIComponent(jobId)}`,
            providesTags: ["Jobs"],
        }),
        // Paste a posting -> the backend's extractor reads it (a paid LLM call) and saves the job.
        createJob: builder.mutation<JobDetail, { description: string }>({
            query: (body) => ({ url: "/jobs", method: "POST", body }),
            invalidatesTags: ["Jobs"],
        }),
        // Also "Dashboard": the signal panel echoes the filtered job's "company · title".
        updateJob: builder.mutation<JobDetail, { jobId: string; body: JobUpdate }>({
            query: ({ jobId, body }) => ({ url: `/jobs/${encodeURIComponent(jobId)}`, method: "PATCH", body }),
            invalidatesTags: ["Jobs", "Dashboard"],
        }),
        // Deleting a job cascades its simulation interviews server-side, so the interview lists (and
        // the resume banner, if one of them was resumable) must re-read too — and the dashboard, whose
        // aggregates are built from those graded simulations.
        deleteJob: builder.mutation<{ ok: boolean }, string>({
            query: (jobId) => ({ url: `/jobs/${encodeURIComponent(jobId)}`, method: "DELETE" }),
            invalidatesTags: ["Jobs", "Interviews", "Dashboard"],
        }),
    }),
});

export const {
    useStartInterviewMutation,
    useSubmitAnswerMutation,
    useSubmitVoiceAnswerMutation,
    useSubmitFinalAnswerMutation,
    useGetScorecardMutation,
    useTranscribeMutation,
    useTtsMutation,
    useGetMyInterviewsQuery,
    useGetInterviewDetailQuery,
    useClaimInterviewQuestionMutation,
    useLazyGetResumeQuery,
    useLazyGetRolesQuery,
    useLazyGetLevelsQuery,
    useGetRoleQuery,
    useGetLevelQuery,
    useLazyGetQuestionTypesQuery,
    useGetQuestionTypeQuery,
    useGetDashboardQuery,
    useLazyGetJobOptionsQuery,
    useLazyGetGradedJobOptionsQuery,
    useGetProfileQuery,
    useUpdateProfileMutation,
    useSetAvatarMutation,
    useDeleteAvatarMutation,
    useGetExperiencesQuery,
    useCreateExperienceMutation,
    useUpdateExperienceMutation,
    useDeleteExperienceMutation,
    useGetProjectsQuery,
    useCreateProjectMutation,
    useUpdateProjectMutation,
    useDeleteProjectMutation,
    useGetProfileSkillsQuery,
    useSaveProfileSkillsMutation,
    useLazyGetSkillsQuery,
    useParseResumeFileMutation,
    useGetQuestionsQuery,
    useSaveQuestionsMutation,
    useGetCustomQuestionQuery,
    useLazyGetCustomQuestionQuery,
    useLazyGetOwnQuestionOptionsQuery,
    useCreateCustomQuestionMutation,
    useUpdateCustomQuestionMutation,
    useDeleteCustomQuestionMutation,
    useGetRoundTypesQuery,
    useLazyGetRoundTypesQuery,
    useGetJobsQuery,
    useGetJobQuery,
    useCreateJobMutation,
    useUpdateJobMutation,
    useDeleteJobMutation,
} = interviewApi;
