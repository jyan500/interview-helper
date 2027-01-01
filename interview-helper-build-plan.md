# Interview Helper — Build Plan

A learning-first roadmap that reuses the MCP + framework skeleton from `mcp-helpdesk` and applies it
to a **voice interview coach**. Same principle as before: **walking skeleton first, then deepen one
slice at a time.** The skeleton is *text-only*; audio is the final slice.

> **Learning project, not production.** Everything stays local/mocked/cheap. The point is to *feel*
> that a voice app is a text app with adapters on the ends — not to ship a polished product.

---

## The one new idea

In `mcp-helpdesk` the new idea was the MCP *provider* boundary. Here it's:

> **STT and TTS are edge adapters, not part of the agent.** The LLM reasons over text either way.
> A voice interview app = (text interview app) + (mic→text on the way in) + (text→speaker on the way
> out). Build and debug the text app fully; the audio is a thin wrapper you add last.

Everything below is in service of proving that ordering.

---

## Phase 0 — Hello, interview server (skeleton)

**Goal:** a one-tool FastMCP server over stdio that hands back an interview question.

- Copy the venv + `.env` + provider wiring from `../mcp-helpdesk/server` (same Gemini setup).
- Seed a tiny `server/data/questions.json` (a handful of behavioral + technical questions with tags).
- Write `next_question(role)` as a single `@mcp.tool` that returns one question from the bank.
- Prove discovery with `python mcp_server.py --list` (no LLM, no DB) — same smoke test as `mcp-helpdesk`.

**Deliverable:** `--list` shows `next_question`; calling it returns a real question dict.

**Checkpoint:** where do the tool's name, description, and arg schema come from? (Docstring + type
hints — identical to `mcp-helpdesk`.)

---

## Phase 1 — The real interview tools & resources

**Goal:** the read/write primitives an interview needs.

- **tools (side effects):** `record_answer(session_id, question_id, answer)` persists a turn to a JSON
  session file; `save_session_summary(session_id, feedback)` writes the final wrap-up.
- **resources (read-only context):** `rubric://{role}` returns the scoring rubric; `question://{id}`
  returns one question by id. These are GETs — context the client pulls in, not actions.
- Decide who owns the session store the same way `mcp-helpdesk` decided who owns the DB session: each
  tool opens/reads/writes the JSON store itself. Leave a design note.

**Deliverable:** record an answer and read a rubric through MCP.

**Checkpoint:** why is `rubric://` a resource but `record_answer` a tool? (Read vs. side effect; who
decides to pull it in — the client attaches a resource, the model calls a tool.)

---

## Phase 2 — Prompts: the interview templates

**Goal:** the two reusable templates that make the coaching consistent.

- `behavioral_interview(role, seniority)` — packages the *interviewer persona + rules*: ask one
  question at a time, wait for the answer, probe with a follow-up before moving on, stay in character.
- `evaluate_answer(question, answer, rubric)` — packages the *grading instructions*: score against the
  rubric dimensions, name one strength and one gap, suggest a concrete improvement.
- Note the primitive contrast again: these are **templates**, not actions or context.

**Deliverable:** invoke `behavioral_interview` and watch it seed a consistent interviewer.

---

## Phase 3 — Drive it with the framework (text-only loop)

**Goal:** the payoff — Pydantic AI runs the interview, you type answers at the terminal.

- Point a Pydantic AI `Agent` at the MCP server as a toolset (stdio), exactly like
  `../mcp-helpdesk/server/pydantic_agent.py`.
- **New vs. helpdesk:** this is a **multi-turn** conversation. Keep `message_history` across turns and
  loop: agent asks → you type an answer → agent evaluates + asks the next → repeat until you quit.
- Guardrails: `max_tokens`, `request_limit`, and a turn cap so a runaway interview can't spin.

**Deliverable:** a full text interview at the terminal — question, your typed answer, feedback,
follow-up — driven entirely by the framework.

**Checkpoint:** the loop that keeps `message_history` and reads input IS the seam where audio goes.
Everything above this line never learns whether the answer was typed or spoken.

---

## Phase 3.5 — Same seam, new adapter: a React/Vite frontend

**Goal:** swap the terminal I/O for a browser, proving a **web UI is the same edge adapter as audio** —
the agent, tools, resources, and prompts stay byte-for-byte unchanged. This is *not* a detour from the
voice goal; it's another instance of the one idea, and it becomes the natural host for Phase 4's audio.

- **The one genuinely new structural thing:** a browser can't call `input()`. Phase 3's loop is a
  single synchronous process that owns the whole conversation; a browser talks in discrete
  request/response. So control inverts — the loop's state has to move **behind an HTTP boundary**,
  stateless-per-request, keyed by `session_id`. That's the same problem any web backend has, and it's
  the real learning nugget of this phase.
- **Backend:** wrap Phase 3's loop in **FastAPI**. `POST /api/session` → new `session_id` + first
  question; `POST /api/answer {session_id, text}` → feedback + next question. The FastAPI process is the
  single MCP client (browser → HTTP → FastAPI → stdio → FastMCP), so **the MCP transport stays stdio** —
  no need to graduate to Streamable HTTP yet. FastAPI now holds `message_history` keyed by `session_id`
  instead of a local variable — that's the terminal loop's job, relocated.
- **Frontend:** **React + Vite** (locked-in stack, not vanilla). React holds only what it renders — the
  current `session_id` and the transcript. The backend stays the source of truth for agent state; don't
  mirror `message_history` into React.
- **The one dev wrinkle:** Vite dev server (`:6173`, hot reload) and FastAPI (`:8000`) are cross-origin,
  so the browser's preflight will block `fetch` unless the server opts in. Add FastAPI's
  `CORSMiddleware` with `allow_origins=["http://localhost:6173"]` (plus the methods/headers the calls
  use). React `fetch` then hits the FastAPI origin directly — no Vite proxy. Keep the allowed origin
  list explicit rather than `["*"]` so it stays honest about who's calling.
- Guardrails carry over unchanged: `max_tokens`, `request_limit`, turn cap — now enforced server-side.

**Deliverable:** run a full text interview in the browser — question, typed answer, feedback,
follow-up — with the terminal loop's logic untouched underneath.

**Checkpoint:** what did moving to a browser change *below* the HTTP boundary? (Nothing — same answer as
audio. The only new work was making the loop stateless-per-request.)

---

## Phase 4 — The new idea: bolt on audio (STT + TTS)

**Goal:** make it a *voice* app by swapping the terminal I/O for audio adapters — and touching nothing
else.

- Define a tiny interface in `voice/adapters.py`: `listen() -> str` (STT) and `speak(text: str)` (TTS).
- Phase 3's loop calls `input()` and `print()`. Replace exactly those two calls with `listen()` and
  `speak()`. **The agent, tools, resources, prompts are byte-for-byte unchanged** — that's the whole
  lesson, and it's the same "the transport is the only thing that changed" move as `mcp-helpdesk`
  Phase 4.
- Start with local/free models to keep spend at zero: e.g. `faster-whisper` (STT), `piper` or
  `pyttsx3` (TTS). Mock them first (`listen()` = `input()`, `speak()` = `print()`) so the seam is
  provably correct before real audio is involved.
- **If Phase 3.5 exists, the browser is the natural adapter home:** the Web Speech API gives you
  `SpeechRecognition` (STT) and `SpeechSynthesis` (TTS) natively — free, cross-platform, no local model
  downloads. `voice/adapters.py`'s `listen()`/`speak()` interface just gets a browser implementation in
  the React app instead of a Python one. The UI and the audio goal converge here.

**Deliverable:** speak an answer into the mic; hear the follow-up question back.

**Checkpoint:** what did adding voice change *above* the adapter line? (Nothing. Say why that's the
point.)

---

## Phase 5 — Optional polish

- End-of-session scorecard: aggregate per-question feedback into a summary rubric score.
- Make evaluation *real* (deferred here on purpose — Phases 3–3.5 cared about the agent-loop
  plumbing, not answer quality, so dummy answers were fine). Two linked pieces:
  - **Wire in the dormant grader.** `evaluate_answer` + `rubric://{role}` exist but nothing calls them;
    the live loop only runs the lightweight `behavioral_interview` persona, and the rubric never reaches
    the agent (it's a *resource* — someone must pull it in). Deliver the rubric to the grader (client
    reads `rubric://` and passes it, or add a rubric tool), and use `evaluate_answer` — ideally with a
    Pydantic AI `output_type` for a typed score per dimension instead of prose. This is what feeds the
    scorecard above.
  - **Tighten the persona against sycophancy.** Observed in Phase 3.5: a dummy answer like "my answer"
    gets canned praise ("that sounds reasonable") — the persona leans polite, never told to flag answers
    that don't address the question, and flash-lite defaults to agreeable. Add explicit rules: call out
    off-topic/evasive/vague answers and press for specifics; base acknowledgment on substance; no generic
    praise. Cheap prompt-engineering edit to `behavioral_interview`; do it once scoring is grounded so
    the interviewer's rigor and the rubric score reinforce each other.
- **Per-answer time limit (optional, toggleable).** Simulate interview pressure: give each answer a
  configurable countdown; when it expires, auto-submit whatever's in the textarea (or lock input and
  submit what's there). Mostly a frontend feature — a countdown in the UI (a `useEffect` timer that
  calls the existing `handleSend` on expiry), with the limit chosen per session (or per question) and an
  on/off toggle since it's an *option*. Optional server side: record time-taken per answer in the session
  store, which could later feed the scorecard ("answered under pressure"). Keep the timer client-side
  first; server-enforced timing is only needed if you don't trust the client.
- Real-time concerns (streaming TTS, endpointing/knowing when you stopped talking, barge-in) — these
  live entirely in the audio layer; note them as the genuinely *new* engineering vs. `mcp-helpdesk`.
- **Robust STT (graduate from the browser Web Speech API).** Phase 4 uses the browser's free
  `SpeechRecognition` for input — but it's Chrome/Edge-only, gives NO endpointing control (Chrome cuts
  off after its own unconfigurable silence timeout; our workaround is auto-restart + manual Stop), and
  ships audio to Google. The robust pipeline replaces its *guts* with three pieces you control:
  1. **Capture raw audio** in the browser via `getUserMedia` + Web Audio/`AudioWorklet` (or MediaRecorder).
  2. **VAD for endpointing** — run a voice-activity model (e.g. Silero VAD in-browser via `@ricky0123/vad-web`)
     that exposes the tunable silence threshold the Web Speech API hides (`minSilenceDuration` etc.). This
     is where "don't cut off a thinking pause" is solved properly.
  3. **Server-side STT** — send the utterance to a FastAPI `/api/transcribe` route (or a WebSocket for
     streaming) running **`faster-whisper`** — the exact STT option this build plan named for Phase 4
     before the browser convergence. Cross-browser, consistent accuracy, offline-capable, audio stays on
     our server.
  Key point: this is STILL just a swap of the INPUT edge adapter. `useSpeechRecognition` keeps its
  `{ supported, listening, start, stop }` contract and `onResult(text) -> setDraft`; only the internals
  change. `handleSend`, the transcript, the agent, and the MCP server never move — the thesis one more time.
- **Audio quality polish (observed in Phase 4 testing, non-vital).** Two rough edges, both edge-adapter swaps:
  - **TTS sounds robotic.** `SpeechSynthesisUtterance` uses the default system voice. Cheap fix: pick a
    better voice from `speechSynthesis.getVoices()` (many OSes ship neural voices, e.g. Windows "… (Natural)")
    and tune `rate`/`pitch` on `speak()`. Robust fix: swap the OUTPUT adapter for neural TTS — Piper (local,
    the build plan's original Phase 4 TTS pick) or a cloud API — same `speak(text)` contract, better audio.
  - **STT mis-transcribes.** Browser Web Speech accuracy is mediocre and mic quality/volume/ambient noise
    matter. The real fix is the robust STT above (VAD + server-side `faster-whisper`, far more accurate);
    user-side, a better mic and clearer/louder speech help. Neither touches the interview loop.
- Semantic question retrieval: graduate `questions.json` to Postgres + pgvector and add a
  `search_questions` RAG tool — a near-verbatim reuse of `mcp-helpdesk`'s `search_docs`.

---

## Phase 6 — (future) Retrieval-grounded interviewing & grading

**Goal:** let the interviewer probe *and* the grader evaluate against **real reference material**
(e.g. a system-design article on rate limiting) instead of only the model's own priors —
especially for open-ended **system-design** questions, where there's no single rubric answer and
grounded, source-backed feedback is much higher quality.

**The design idea (and why it's a clean fit):** after Phase 5 the model no longer calls tools —
question-selection and recording are *deterministic*, so the client owns them. Retrieval is the
opposite: *which* source to look up and *how* to use it is open-ended judgment only the model can
make in-context. So this phase **re-grants the model a tool for exactly that**, while the
deterministic spine stays in the client — the mature hybrid. It's also where the MCP boundary
stops being overhead and starts paying off: the model becomes an MCP client again and MCP's core
"the agent decides what to invoke" benefit is finally cashed in.

**Sketch:**
- Add a RAG **tool** (not a resource — the model chooses the query) to the MCP server, e.g.
  `search_reference(query)`: embed the query, pull the most relevant chunks from a corpus of
  system-design articles, return excerpts. This is the same shape as `mcp-helpdesk`'s `search_docs`
  and reuses the Phase 5 pgvector work — just pointed at an article corpus, not the question bank.
- Give `turn_agent` (and/or the grader) that toolset: `Agent(model, toolsets=[reference_toolset],
  output_type=TurnReply, ...)` — pydantic-ai lets an agent call tools *and* still return a typed
  output (verify the call shape at build time). The model decides mid-turn whether to search, then
  grounds its follow-up/hint (or the grade) in what it finds.

**Caveats to plan for:** the "don't give away the answer" persona rule gets sharper now that the
model holds authoritative material (use it to *probe*, not hand over the solution); retrieved text
is interviewer/grader context, **not** the candidate's answer (keep it out of `record_answer`);
cost/latency rise per turn, so `request_limit` matters more.

---

## Cost guardrails (unchanged from `mcp-helpdesk`)

- Local STT/TTS; mocked/test-mode everything else.
- Cap `max_output_tokens` and the agent's `request_limit`; add a turn cap on the interview loop.
- Keep the per-project Gemini Spend Cap.
- Log token counts / latency per turn.

---

# PRODUCTION MIGRATION (post-learning pivot — started 2026-07-31)

> The phases above (0–6) were the **learning-first scaffold**. From 2026-07-31 the project pivots to a
> **production deploy**. This section supersedes the "learning project, not production" posture for all
> NEW work. It is self-contained so a fresh session can pick up mid-migration — read the **Current
> status** block first to see what's already done.

## Why (goals, in the user's words)

A proper database; user authentication + saved interview sessions; non-robotic voice; grading that
pulls from real reference material; and **role-level-aware** interviewing/grading (entry / mid / senior
get different questions and level-calibrated feedback).

## Locked decisions

- **Frontend shape (C):** keep the existing **Vite + React SPA** (do NOT rewrite to Next.js). Add
  Supabase auth *into it* now. A Next.js marketing/landing site is a **later** add (`www` → SPA `app`),
  explicitly out of scope for this migration.
- **Backend stays Python.** FastAPI + Pydantic AI + FastMCP are the untouched agent/MCP core. Supabase
  provides **Postgres + Auth + pgvector**. The SPA calls FastAPI with the Supabase JWT.
- **Session state → Postgres as the single source of truth** (drop the in-memory `SESSIONS` dict in
  `server/api.py`). Each `/api/answer` loads state → runs the turn → writes back. Survives restarts +
  horizontal scale; gives "resume later" for free. NO in-memory write-through cache (premature; the LLM
  call dwarfs a DB round-trip). Redis can front this same design later if ever needed.
- **TTS = OpenAI TTS** — new `/api/tts` proxy route, mirroring the existing `/api/transcribe` swap.
- **Grading grounding = per-question authored "reference briefs"** we write ourselves (structured like
  HelloInterview: leveling bands entry/mid/senior + tiered bad/good/great concept anchors + tradeoffs,
  but our own prose to avoid copyright/ToS). Deterministic `question_id → brief` (a `reference://{id}`
  MCP **resource**), **NOT** RAG/pgvector — one known brief per question is a join, not retrieval.
  pgvector/RAG is deferred to when briefs get long or the bank outgrows hand-authoring. Anchors phrased
  as *demonstrated capability*, not keywords (avoid keyword-bingo grading). Detail is a per-question
  dial, thickened only where testing shows the grader drifting.
- **Grader gets its own (stronger) model,** separate from the interviewer's Gemini flash-lite
  (`gemini-3.1-flash-lite-preview`). Grading runs once per session (low volume) so a better model is
  cheap and lets us keep briefs minimal.
- **Auth verification = JWKS, not a shared secret.** Supabase's new projects use asymmetric **JWT
  signing keys**; the backend verifies tokens against the JWKS endpoint
  (`{SUPABASE_URL}/auth/v1/.well-known/jwks.json`) with PyJWT's `PyJWKClient`. So there is deliberately
  **no `SUPABASE_JWT_SECRET`** in the env. (Legacy HS256 fallback only if a project still uses it.)
- **Frontend libs to add:** `react-router` (page nav: login / app / history — also triggers the SPA
  rewrite on Vercel), `react-hook-form` (login/signup validation; optionally the interview textarea),
  `@supabase/supabase-js`.
- **Deploy:** SPA (static) on **Vercel** (needs `client/vercel.json` SPA rewrite + `VITE_` env vars) ·
  FastAPI on **Render/Railway/Fly** · Supabase managed.
- **Future dual-mode (deferred):** a **voice mode** (TTS+STT) vs a **text-only mode**, chosen per
  session so the two aren't conflated. Design implication NOW: keep audio adapters (`speak()` / the
  whisper mic hook) invoked behind a single **mode flag** so the later split is trivial — don't
  hard-wire TTS/STT into the interview flow.

## Environment facts verified this session

- Python **3.14.3**; installed: `sqlalchemy[asyncio]` 2.0.51, `asyncpg` 0.31.0, `alembic` 1.18.5,
  `pydantic-ai` 2.13.0, `fastmcp` 3.4.4, `openai` 2.46.0, `PyJWT` 2.13.0 (+ `joserfc` available).
- **DB connection validated** through the Supabase **session pooler** (port **5432**, NOT the 6543
  transaction pooler which breaks asyncpg prepared statements). `DATABASE_URL` uses the
  `postgresql+asyncpg://` scheme and the `postgres.<project-ref>` pooler username. Server reports
  **PostgreSQL 17.6**, **pgvector 0.8.2 enabled**.
- **pydantic-ai message serialization** (for storing `message_history` as JSONB): dump with
  `ModelMessagesTypeAdapter.dump_python(messages, mode="json")`, load with
  `ModelMessagesTypeAdapter.validate_python(...)` (both from `pydantic_ai.messages`);
  `result.all_messages_json()` also exists. Verified against 2.13.0.
- **Env files (already configured, gitignored, NOT tracked):**
  - `client/.env`: `VITE_API_BASE_URL`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` (publishable key
    `sb_publishable_…`).
  - `server/.env`: `GEMINI_API_KEY`, `OPENAI_API_KEY`, `DATABASE_URL` (asyncpg session pooler),
    `SUPABASE_URL`. (No JWT secret — JWKS.)
- **Schema naming gotcha:** do NOT name a table `references` (SQL reserved word) — use
  `reference_briefs`.

## Phases (dependency/risk order — storage+auth first, audio+deploy last)

### Phase A — Durable storage on Supabase Postgres  *(IN PROGRESS)*
- **New `server/db/` package:** SQLAlchemy 2.0 **async** engine + `async_sessionmaker` (`engine.py`),
  declarative models (`models.py`), reading `DATABASE_URL` from env.
- **Schema:** `roles`, `rubrics` (per role: dimensions JSONB + scale), `questions` (`id`, `role_id`,
  `type`, `text`, `tags` JSONB, `level` nullable-until-Phase-D), `sessions` (`id`, `user_id`
  nullable-until-Phase-B, `role`, `level`, `persona`, `asked_ids` JSONB, `current_qid`, `current_qtext`,
  `followups_used`, `max_followups`, `message_history` JSONB, `summary`, `done`, `created_at`,
  `updated_at`), `turns` (`id`, `session_id`, `question_id`, `answer`, `at`), `scorecards` (`session_id`,
  `overall`, `dimension_averages` JSONB, `answers` JSONB, `role`, `level`, `created_at`),
  `reference_briefs` (`question_id`, `brief`) — table created now, populated in Phase E.
- **Alembic** migration setup (env.py points at `db.Base.metadata`, async engine) + initial migration.
- **Seed script** loading the current `server/data/questions.json` into `roles`/`rubrics`/`questions`.
- **Rewrite tool BODIES to hit the DB, signatures unchanged** (so `mcp_server.py`, agent, client don't
  move): `server/tools/questions.py` (`next_question`, `get_question`, `list_questions`, `get_rubric`)
  and `server/tools/session.py` (`record_answer`, `get_session`, `save_session_summary`). Async DB
  access inside these — note MCP tool bodies can be `async def`. **← scaffold these as worked-example +
  TODO (real learning exercise), unlike the engine/models which are written complete.**
- **Relocate session state** in `server/api.py` from the `SESSIONS` dict to the `sessions`/`turns`
  tables (load → run turn → write back). Serialize `message_history` per the helpers above.
- **Verify:** `python -m tools.questions` reads the DB; `curl -X POST localhost:8000/api/session`
  writes a `sessions` row; a full interview writes `turns`.

### Phase B — Supabase auth end to end
- **Frontend:** `@supabase/supabase-js` client module; login/signup views (`react-hook-form`
  validation); `react-router` + a `<ProtectedRoute>`; store the Supabase session; inject the JWT into
  every API call via RTK Query `prepareHeaders` in `client/src/api.ts`. Supabase config via `VITE_` env
  (already set) surfaced through `client/src/constants.ts` (extend the existing pattern).
- **Backend:** a FastAPI dependency that verifies the Supabase JWT **via JWKS** (`PyJWKClient` against
  `{SUPABASE_URL}/auth/v1/.well-known/jwks.json`, `algorithms=["ES256","RS256"]`,
  `audience="authenticated"`), extracts `user_id` (`sub`), applied to interview routes; thread `user_id`
  into session creation.
- **RLS** policies on the tables as defense-in-depth.
- **Verify:** sign up in the SPA, confirm the JWT reaches FastAPI; unauthenticated calls → 401.

### Phase C — Save & list interview sessions per user
- **Backend:** `GET /api/sessions` (my sessions), `GET /api/sessions/{id}` (transcript + persisted
  scorecard); persist the scorecard on `/api/scorecard` (write a `scorecards` row) instead of only
  returning it.
- **Frontend:** a **History** view (role/level/date/overall) drilling into the saved transcript +
  scorecard, reusing `ScorecardView` in `client/src/App.tsx`.
- **Verify:** finish an interview, reload, see it in History.

### Phase D — Seniority-aware questions & interviewing
- **Data:** populate `questions.level` (entry/mid/senior); add enough questions per role×level to run an
  interview. Rubrics may carry level-specific expectations.
- **Selection:** extend `next_question(role, level, asked_ids)` to filter by level (body in
  `server/tools/questions.py`, tool signature in `mcp_server.py`, client calls in `server/api.py`).
- **Kickoff:** role + **level picker** in the SPA before starting; store `level` on the session; thread
  `seniority` into the `behavioral_interview` prompt (already accepts it).
- **Verify:** pick entry vs senior → different questions.

### Phase E — Grounded, level-aware grading
- **Data:** author `reference_briefs` per question (tiered concept anchors + level bands). Seed the
  system-design ones first (e.g. `be-2` rate limiter).
- **MCP:** add `reference://{question_id}` **resource** in `server/mcp_server.py` + `get_reference`
  body in `server/tools/questions.py`.
- **Grader (`server/grading.py`):** give `grader_agent` its **own stronger model**; `grade_one` fetches
  the brief + passes it and the session `level` into `evaluate_answer` (`server/mcp_server.py`), which
  grounds scoring in the brief, calibrates to level, and rewards demonstrated understanding over
  keywords. `/api/scorecard` reads `level` from the session and passes it through.
- **Verify:** grade the same answer at two levels → brief + level change the feedback.

### Phase F — Neural TTS (OpenAI)
- **Backend:** `POST /api/tts` proxying OpenAI TTS (reuse the lazy `AsyncOpenAI` client already in
  `server/api.py`), returns audio bytes.
- **Frontend:** swap the body of `speak()` in `client/src/voice/speech.ts` to POST text → play the
  returned audio, **keeping the `speak(text)` contract** so `App.tsx` is untouched. Gate `speak()` +
  the mic behind the **mode flag** (future voice/text-only split). Drop the `SpeechSynthesis`/voice
  picker once the new path works.
- **Verify:** hear the OpenAI voice replace the robotic one, no `App.tsx` change.

### Phase G — Production hardening & deploy
- **Config:** all secrets/URLs via env (`DATABASE_URL`, `SUPABASE_URL`, `OPENAI_API_KEY`,
  `GEMINI_API_KEY`, grader model id, CORS origins). Make CORS `allow_origins` in `server/api.py`
  env-driven (the deployed Vercel origin, not just `localhost:6173`).
- **SPA:** `client/vercel.json` with the SPA rewrite `{"rewrites":[{"source":"/(.*)","destination":
  "/index.html"}]}`; set `VITE_*` vars in Vercel (build-time, public — never a secret).
- **Backend:** `Dockerfile` / Render-Railway build config for FastAPI; MCP server runs as its stdio
  subprocess via the existing lifespan. Keep `max_tokens` / `request_limit` / turn-cap guardrails.
- **Deferred future:** pgvector RAG; streaming TTS / VAD endpointing; Next.js landing; dual practice
  modes.

## Files at the center of the work

- `server/db/` (new: `engine.py`, `models.py`, Alembic env + versions, seed script)
- `server/tools/questions.py`, `server/tools/session.py` — bodies → Postgres; signatures grow `level` /
  `get_reference` (scaffold-style TODOs)
- `server/mcp_server.py` — add `reference://{question_id}` resource; thread `level`
- `server/grading.py` — grader gets its own model; `grade_one` consumes brief + level
- `server/api.py` — JWKS-auth dependency, `user_id` on sessions, session state → Postgres,
  `GET /api/sessions[...]`, `/api/tts`, env-driven CORS, persist scorecard
- `client/src/api.ts` — JWT header injection; session-history + tts endpoints
- `client/src/App.tsx` — router, auth gate, role+level picker, History view, mode flag
- `client/src/voice/speech.ts` — `speak()` → `/api/tts`
- `client/src/constants.ts`, `client/vercel.json`, `client/.env` — Supabase + API config
- new: Supabase client module, login/signup views, `<ProtectedRoute>`

## CURRENT STATUS (resume point)

*2026-12-31: **Run candidate code, Phase 6 (run it in the turn and the grade) CODED; awaiting re-seed + the
interview-263 regression replay** (Phase 5 merged; Phase 6 on branch `phase-6-add-judge0-calls-to-backend`).
- `server/code_execution.py`: `run_candidate_code(language, code, harness)` builds (harness.languages.build), runs
  (code_runner, one paid submission), judges (in a thread: validate mode's subprocess blocks) and returns the
  `code_run` dict (status pass/fail/error/compile_error/not_run, examples, load/compile/program errors, seconds,
  `summary`). `summarize` writes the models' text ("Example 1: FAIL at call 8, get(1): returned 1, expected -1.");
  `compile_errors` maps compiler lines to the candidate's (TS -1); `program_error_text` strips Judge0's run.sh
  wrapper. Values/messages truncated. not_run (no harness for the language, sandbox failure, our validate failing)
  has an empty summary, so the models read the code as before.
- `tools.questions.load_code_harness(slug)` (spec, compare, validate_code, examples; None without a harness), read
  only when a turn brings code. `tools.interview.save_open_turn_code_run` (shares `_save_on_open_turn` with the
  diagram) and `load_last_code_runs(interview_id)` (each question's last run among answered turns). NOT added to
  get_interview's turns: those reach the browser (History detail, MCP resource); results are models-only.
- `routers/interviews._run_sent_code` (called from `_prepare_answer`, so /answer, /answer/voice and /final-answer):
  code sent + harness -> run, store on the open turn before the model decides, PERF_LOG line `code run: ...`. The
  summary goes into the MODEL's message only, labelled as a system note the candidate can't see, error text as
  program output. The scorecard passes each question's last run summary to `grade_one(code_run=)`;
  `prompts.evaluate_answer` then states it as fact (correctness must agree, a failure can't score 5, no hand
  trace) and keeps the old trace instruction only when there's no run.
- `data/questions.json` coding `interviewer_guidance`: treat the run as fact; on a failure don't call it correct or
  move on; ask them to walk the failing example, name it (and the call) only if stuck, never the fix. NEEDS a
  re-seed; personas are frozen at kickoff, so only new interviews get it.
- CodingPanel footer: "It's run on the problem's examples, and the interviewer sees the results." when the problem
  has starter code (= a harness), else "It isn't run."
- Checked, free: `code_execution` self-checks; a local end-to-end (real DB harnesses, programs run on this machine)
  over a buggy/fixed Python LRU, a JS syntax error, an IndexError, an infinite loop, a validate-mode fail (Course
  Schedule II: "course 0 comes before its prerequisite 1"), Java and TS compile errors, Ruby (not_run); grader
  prompt with/without a run; imports; `npx tsc`. Paid: 4 Judge0 runs (Python TLE -> Example 1 "time limit
  exceeded", C++ segfault, the Java wrong LRU -> "Example 1: FAIL at call 8, get(1): returned 1, expected -1", a
  TS runtime error at the candidate's line 3).
- Re-seeded 2026-12-31 (guidance row only). Regression replay (scratchpad `replay_phase6.py`; 263's stored persona
  with the new guidance, its last LRU turn, the real run in the prompt as _run_turn builds it; 6 interviewer + 4
  grader calls, 2 Judge0 runs):
  - BUGGY: run "Example 1: FAIL at call 8, get(1): returned 1, expected -1". Interviewer 3/3 ask_followup, none
    gives the fix, but 2/3 name the failing call right away rather than "only if stuck" (one says key 1 "remained
    in the cache"). Grader 2/2 Code correctness 3 with call 8 in the gap (its explanation of WHY blames capacity
    tracking, not the real cause: new keys go to the evicted end).
  - FIXED (new key moved to the front): run passes. Interviewer 3/3 closes. Grader correctness 4 and 5 (the 4
    docks the earlier bugs fixed under probing).
- Guidance tightened (first probe walks the example without saying it failed) + the grader told to state the run's
  facts and not guess a cause; re-seeded; buggy rerun (3+2 calls, 1 Judge0): still no close and no fix, but 2/3
  still name the failing call at once. User: leave disclosure as is.
- Interview 266 (user's browser test, matchsticks, a dfs() argument-count error): the run caught it, but the reply
  said it twice: `reaction` announced the cause, then `followup` asked about it. Fixed in the run note itself
  (`_run_turn`): keep the run out of `reaction`; act on it once, in `followup`. Replayed 266's turn (3 calls): 3/3
  reactions assess only the approach, the run appears only in the follow-up. The note is code, so it applies to
  in-flight interviews too (after a server restart), unlike the persona's guidance.
**Next action:** commit Phase 6 (user's call); Phase 7 (hardening) after.*

*2026-12-30: **Run candidate code, Phase 5 (starter code in the editor) CODED; awaiting a browser pass** (Phase 4
merged; Phase 5 on branch `phase-5-prefill-editor-starter-code`, uncommitted).
- Server: `tools/interview.plan_question(..., harness_spec)` adds `starter_code` ({language: stub} for all five,
  from `harness.languages.stub`; None without a harness) to every PlanQuestion: start (`first_question`, one extra
  scalar query), each advance (`load_interview_state`'s plan query outer-joins `coding_harnesses.spec`) and resume
  (`selectinload(current_question.harness)`). Checked read-only against the DB: a `cb-` question carries all five,
  a behavioral one None, the next planned coding question True.
- Python stubs now have LeetCode's type hints (`harness.languages.python_type`: `List[int]`, `Optional[TreeNode]`,
  `'Node'`), so the Python harness now provides LeetCode's no-import names (`python_runner.leetcode_names`: typing,
  collections, heapq, bisect, functools, itertools names, plus math/re/string/... modules and `inf`; not
  `from math import *`, which would shadow pow). They're in `before`, so the "only class" fallbacks never pick one;
  `find_codec` now skips `before` names too. `dump_quad(None)` -> None (was a harness crash; JS already did this).
  Runnable Python stubs return typed defaults (`python_default`), like the other languages.
- `check_harnesses` runs Python locally now (`--languages python`; in the defaults): sweep 240/240, the 14 Python
  solutions pass. `harness.python`, `check_bank --self-test` and the full `check_bank` (240) pass.
- Client: `PlanQuestion.starter_code`; helpers `starterCode` / `hasOwnCode`. SessionPage puts the starter in the
  editor on a fresh start, an advance, a resume with nothing sent yet, and a language switch to a language with no
  draft; never over typed code. An untouched starter isn't "changed" code, so it's never sent with an answer.
  `npx tsc` clean.
**Next action:** browser pass (a coding question opens on the stub in each language; switching keeps typed drafts;
a clarification with an untouched stub sends no code; resume); commit; then Phase 6 (run the code in the turn and
the grade; the panel's "It isn't run" line changes there).*

*2026-12-29: **Run candidate code, Phase 4 (schema + export + seed) DONE and applied; awaiting commit** (Phase 3
merged as PR #93; Phase 4 on branch `phase-4-database-migration`, uncommitted).
- Migration `b218feea6dd3` (revises `d8f0b2c4e6a9`): `question_examples` (question_id FK cascade, position, input
  JSONB, expected JSONB nullable since some answers are null; unique (question_id, position)), `coding_harnesses`
  (question_id unique FK cascade, spec JSONB, compare_mode with a check constraint over `models.COMPARE_MODES`,
  validate_code set exactly when compare_mode is validate, by a second check), `turns.code_run` JSONB nullable.
  RLS on with NO policies for the two new tables (deny-all like `reference_briefs`, not public-read as the plan
  said: no browser reader, and validate code / specs are grading internals). `Question.examples` / `.harness`
  relationships (lazy="raise", delete-orphan).
- `authoring/export_bank.py` now writes each entry's `examples` ([{input, expected}], expected = the checked
  reference's results) and `harness` ({spec, compare, validate?}). Re-exported: 240 problems, 480 examples, 6
  validate-mode. Only other change in data/coding_bank.json: Remove Element / Remove Duplicates text, the Phase 2
  LeetCode-style wording (return k) that hadn't been exported yet.
- `db/seed.py` syncs examples (by position: update, add, drop extras) and the harness on every coding bank question,
  in place like the text. `_sync_examples` / `_sync_harness` checked offline on unsaved objects.
- Free checks: models configure; `alembic upgrade --sql` renders the expected DDL; single head `b218feea6dd3`.
- Applied 2026-12-29: `alembic upgrade head` -> `b218feea6dd3`; first seed added examples=480, harnesses=240, the
  second added 0. In the DB: 480 examples, 240 harnesses (exact 212, unordered 14, unordered_nested 8, validate 6,
  validate code on exactly those 6), no `cb-` question without a harness, RLS on for both tables, `turns.code_run`
  jsonb; LRU example 1's expected is `[null, null, null, 1, null, -1, null, -1, 3, 4]`.
**Next action:** commit Phase 4 (user's call); then Phase 5 (editor stubs).*

*2026-12-28: **Run candidate code, Phase 3 (JS/TS, Java, C++ harnesses) DONE and checked, locally and in Judge0;
awaiting commit** (Phase 2 merged as PR #92; Phase 3 on its own branch, uncommitted).
- `server/harness/`: `javascript.py` + `javascript_runner.js` (one runner for both: JS runs the code in a `vm`
  context as `<candidate>`, so syntax errors come back as load errors with a line; TS pastes the code under
  `// @ts-nocheck` for tsc and maps runtime lines back through tsc's source map), `java.py` + `java_runner.java`
  (reflection: finds Solution's method by name, any class's, or Solution's only method; converts each argument to
  the declared type, so `int[]` and `List<Integer>` both work; imports go on the candidate's line 1, so line numbers
  are theirs), `cpp.py` + `cpp_runner.cpp` (templates read the argument types off their method's signature; `#line`
  makes compile errors name `solution.cpp:<their line>`; C++ can't look names up, so it needs LeetCode's exact
  `class Solution` + method name, or `Codec`/`Solution` for a codec, picked by a SFINAE trait), `languages.py`
  (one `build(language, ...)` / `stub(language, spec)` door for Phase 6), `code_text.py`.
- Every runner now prints `{"started": i}` before each example; `judge(..., program_error=)` blames a crash or time
  limit on that example instead of "not run" (C++ segfaults end the program).
- `stub(spec)` per language (LeetCode's shapes; Phase 5 shows them). `runnable=True` returns defaults, for the sweep.
- `code_runner`: TypeScript is Judge0 id **94** (5.0.3), not 101: 101's environment doesn't activate and compiles
  with tsc 3.7.4 (checked with `--version`). `COMPILER_OPTIONS`: TS `--target es2022 --lib es2022 --sourceMap` (ES5
  silently breaks `for..of` on a Map; the DOM lib's global `Node` clashes with LeetCode's), C++ `-std=gnu++20 -O2`.
- `authoring/check_harnesses.py`: hand-written solutions in `authoring/harness_solutions/<language>/` (20 shapes per
  language + `cb-lru-cache.wrong.*`, interview 263's bug, which must fail example 1 at call 8), and `--sweep`
  (every problem's runnable stub must compile and answer every example). Local when the toolchain is here (node,
  client's tsc, javac 8), Judge0 for C++ (one stub per distinct shape: 113, not 240).
- Verified, free: all 63 JS/TS/Java solution runs pass (the wrong LRU fails at call 8 in each); the local sweep is
  720/720 (JS, TS, Java x 240); `harness.python`, `harness.spec`, `check_bank --self-test` and full `check_bank`
  still pass. Paid so far this phase: 8 Judge0 runs (5 compiler probes + the C++ LRU fixed/buggy and two-sum, as expected).
- For Phase 6: a TS compile error's line is theirs + 1 (the `@ts-nocheck` line); Java's `Main.java:N` and C++'s
  `solution.cpp:N` are theirs.
- JS/TS get LeetCode's built-in heaps (`PriorityQueue`, `MinPriorityQueue`, `MaxPriorityQueue`, from
  @datastructures-js/priority-queue) as globals: `makePriorityQueue` in `javascript_runner.js`, taking both API
  styles, since LeetCode's version isn't documented: v6 (key function / comparator, `dequeue()` -> element) and
  v4/v5 (`{priority}` option or `enqueue(x, priority)`, `dequeue()` -> `{priority, element}`). Known gap: v5 code
  with neither (`new MinPriorityQueue(); enqueue(5); dequeue().element`) gets v6's bare element. Four JS + two TS
  heap solutions (find-median, last-stone-weight, k-closest, task-scheduling) cover each style.
- Verified in Judge0 (205 paid runs, ~$0.35, plus the 8 above): C++ solutions 21/21, C++ sweep 113/113, JS/TS/Java
  solutions 71/71 (TS also runs the JS files); the wrong LRU fails at example 1 call 8 in every language. Local again
  after the heaps: JS/TS solutions 50/50, JS/TS sweep 480/480.
**Next action:** commit Phase 3 (user's call); then Phase 4 (schema + seed).*

*2026-12-26: **Run candidate code against the bank's examples, Phases 0-2 DONE** (Phase 1 merged as PR #91;
Phase 2 on branch `phase-2-typed-harness-spec-for-remaining-languages`, uncommitted). Why: interview 263's LRU code put new keys at the
evicting end of its OrderedDict (Example 1 fails on call 8), yet the interviewer closed it as correct and the
grader gave Code correctness 5/5. Replays showed hand-tracing can't fix it: required `code_trace` fields, and
then thinking on, still "auto-corrected" near-textbook code to its intent (all runs MATCH). So: run the code.
Decisions (user): Judge0 CE SaaS via RapidAPI ($0.0017/submission), all five editor languages, results go to
the interviewer + grader only (no candidate Run button). Full plan:
`~/.claude/plans/let-s-just-remove-the-witty-gosling-of-a136c90f-94e8-4f94-af34-492be90c9740.md`.
- **Phase 0:** the trace experiment reverted (never committed), DB coding guidance re-seeded back.
- **Phase 1:** `server/code_runner.py`: `run_program(language, source) -> RunOutcome` (accepted /
  compile_error / runtime_error / time_limit / internal_error). Submit + poll (this deployment has wait=true
  off), base64, `CODE_RUNNER_URL` / `CODE_RUNNER_KEY` in .env. Live-verified: hello world in all five languages,
  a real runtime error and compile error. ~3-5s per run end to end. Java must be `public class Main`.
- **Deferred to Phase 7 (user):** per-user daily run cap, random result sentinel, prompt-injection-safe output,
  stdout cap, tighter CPU/wall limits, Judge0 retention note.
- **Phase 2 DONE (2026-12-26, uncommitted):** `server/harness/`:
  - `spec.py`: type vocabulary + `spec_problems`.
  - `python.py` + `python_runner.py`: generator + runner. The candidate's code is exec'd as `<candidate>`, so
    syntax errors are reported and line numbers are theirs. Calls are positional. LeetCode node classes are
    provided. One sentinel-prefixed JSON record per example.
  - `judge.py`: compare modes with float tolerance; a class problem's first differing call; `validate` run in a
    subprocess.
  - Every `authoring/problems/*.json` has a `"harness"` spec, inferred by a one-off script, checked against
    examples + 200 random inputs + results; no int needed widening to long.
  - Remove Element / Remove Duplicates are now LeetCode style (return k, nums in place; user decision), also in
    batch9.py. `write_batch` keeps an existing file's spec.
  - `check_bank` check 5: the spec fits, and a candidate-style solution passes THROUGH the Python harness:
    201 run their reference directly, 25 are wrapped in converters written independently of the harness's, and 14
    use hand-written `authoring/harness_solutions/python/*.py`. The runner enforces the statements' rules: Mountain
    <= 100 get calls, guess <= bit_length + 1, deep copies can't reuse nodes.
  - Verified: all 240 pass check_bank; `--self-test` catches a wrong answer, a crash with its line, a mistyped spec;
    `python -m harness.python` covers the negative cases; the LRU harness on Judge0 (2 runs): the buggy 263 code
    FAILS at call 8, the corrected code passes.
  - NOT yet exported/seeded: the two reworded statements reach the DB via Phase 4's export.
**Next action:** commit Phase 2; then Phase 3, the JS/TS, Java and C++ generators.*

*2026-12-22: **Coding bank expansion to the rest of the NeetCode 250 DONE; NEXT: user re-runs the seed** (uncommitted). Decisions (user):
all remaining problems except Bit Manipulation (178 more, 240 total); class-design problems in an OPERATIONS format
(operations + arguments, results with null for no return value); problems with several correct answers use the new
`"compare": "validate"` mode (a per-problem `validate(answer, **args)`); interactive problems (Guess Number, Find in
Mountain Array) included, with the hidden value in the examples; in-place problems return their result (count + kept
values, or the changed list). `check_bank.py` also gained an optional `check_input(**args)` run on every example and
random input (catches hand-written examples that break their own constraints). `coding_sources.json` now lists all
240. Result: batches 7-24 written; all 240 pass check_bank (solve vs brute vs blind reader, 302 cases each), every
batch blind-read clean, and `export_bank` wrote `data/coding_bank.json` (240) plus 240 briefs. Validate mode: Delete
Node in a BST, Reorganize String, Longest Happy String, Course Schedule II, Alien Dictionary, Build a Matrix.
Quad tree output format (ours): a leaf is 0/1, a split region a list of 4 quarters (TL, TR, BL, BR).
Every batch's results are also compared by hand with its explanations (caught one wrong example in Jump Game VII);
earlier: batches 7-14 blind-read
clean (one clarification added: Single-Threaded CPU, a task arriving as another finishes is available). Next: `python -m db.seed` (user), then optionally re-run
the bank evals.
- Process per batch: write `authoring/batches/batchN.py`, `python -m authoring.write_batch batchN`, `python -m
  authoring.check_bank <slugs>`, blind packet (`--blind-packet`) to a fresh subagent, re-check, fix guessed rules.
- `export_bank` refuses until all 240 pass, so the app keeps the 62 until the expansion is done (then export + seed).
**Next action:** Medium batches (119), then Hard (23); then export, seed, and re-run `evals` on bank-all.*

*2026-12-22: **Coding question bank, Phases 4-5 DONE: the coding-bank plan is complete** (uncommitted).
- **Phase 4 (measure):** `evals/bank.py` + `evals/generate.py` build bank rounds with the app's picker (`--all-bank`
  writes every problem once); `score.py` caches coding labels by question (`evals/runs/judge-cache.json`), so each
  bank problem is judged once ($0.19 for all 62). The entry band in `evals/checks.py` is now Easy then Easy-or-Medium.
  Bank rounds vs the generated baseline: false explanations 0/48 (was 14/46), wrong level 0/48 (14/46), missing rule
  0/48 (13/46), wrong results 0/96 (4/92), repeated problems 0/48 (9/46), kickoff instant. The judge rated all 62 at
  their LeetCode difficulty. Hand-check fixed one real example error (Crossing a Flooding Grid had a 9 in a 0-8
  grid: checks test solutions, not hand-written example inputs) and three explanations; re-exported and re-seeded.
  Repeating a category across separate interviews is fine (user).
- **Phase 5 (cleanup):** coding generation removed from `simulation.py` (example checker, coding fields, retry loop;
  `render_*` kept for the bank's tools); `evals/variants.py` removed; `evals/generate.py` now does bank coding +
  generated system design; `judge.py` loads .env via pydantic_agent. The coding round's `question_guidance` is now ""
  in questions.json (re-seed to sync the DB). Data: the 58 generated coding questions and the 30 job coding
  interviews that used them were deleted (test data; 98 -> 68 interviews; the 7 user-owned coding questions kept).
  Local backups in `server/db/backups/` (gitignored). Verified: free checks, `import api`, a live behavioral and
  system-design generation.
**Next action:** commit; optionally re-seed so the DB's coding question_guidance is emptied.*

*2026-12-18: **Coding question bank, Phase 3 (job coding rounds pick from the bank) CODED, awaiting migration +
a live round** (uncommitted). Seed ran: 62 bank coding questions + briefs, no role pairing. Changes:
- Migration `d8f0b2c4e6a9`: `round_types.uses_question_bank` (true for coding, backfilled), also in the model,
  questions.json (one line per round, file not reformatted) and the seed.
- `tools/coding_bank.py`: `pick_round_questions(level, recent_ids)`, plain code. Slots: entry Easy then Easy-or-Medium
  (level picked 50/50), mid Medium x2, senior Medium then Hard; the two in different categories (tags); skips
  recent ids, falling back to the one asked longest ago. Free checks: `python -m tools.coding_bank`.
- `tools/interview.py`: `list_recent_round_question_ids`; `create_interview(bank_questions=[slugs])` freezes them as
  the plan (`_bank_plan` refuses anything that belongs to a job or a user).
- `routers/interviews.py` kickoff: a `uses_question_bank` round picks (window = last 100 questions, so nothing
  repeats until a level runs out; simulated: 32 distinct of 32 over 16 mid rounds) instead of `generate_round`; no
  LLM call at kickoff.
- Detail page: new `savable_question_ids` (`tools/custom_questions.savable_question_slugs`); "Save to My questions"
  shows only on generated questions, since bank problems can't be claimed.
- Note for Phase 4: entry's second slot can be Medium, which `evals/checks.py`'s band (1-2) calls too hard.
**Next action:** user runs `.venv/Scripts/python.exe -m alembic upgrade head` (the app's queries need the column),
then one coding round in the app; then Phase 4 (evals on bank rounds).*

*2026-12-17: **Coding question bank, Phase 2 (seed) READY, user to run the seed** (uncommitted). The bank lives in
its own file, `server/data/coding_bank.json` (not inside questions.json: re-dumping that hand-authored file would
reformat all of it), written by `python -m authoring.export_bank`, which runs the full check first and refuses
unless all 62 pass; briefs copied to `data/reference_briefs/cb-*.md`. `db/seed.py` loads it: a coding question per
entry with its level and a category tag, NO `question_roles` pairing (so Practice and the bank browser don't see
them), updated in place on re-seed (the authoring folder is the source; turns keep their own prompt text). Dry run in
a rolled-back transaction: 62 questions + 62 briefs + 17 tags, 0 role pairings, Practice's pool unchanged (33).
The seed also re-syncs round guidance in place as always, which fixes the stale coding `question_guidance` row.
**Next action:** user runs `.venv/Scripts/python.exe -m db.seed`; then Phase 3 (job coding rounds pick from the bank,
`round_types.uses_question_bank`, no LLM call at kickoff).*

*2026-12-17: **Coding question bank, Phase 1 (write the problems) DONE, awaiting review** (uncommitted; the app is
unchanged). Plan: `~/.claude/plans/polymorphic-nibbling-crystal-of-5ed33ffb-3837-4c78-a488-a72481c044fe.md`. Coding
rounds will pick 2 problems from a reviewed bank instead of generating them (the A/B test showed generation keeps
making mistakes). Decisions (user): problems chosen from the NeetCode 250 list (`ascherj/neetcode-250-guide`, names /
difficulty / category only), written in our own words (no scraping: LeetCode's terms), Bit Manipulation excluded,
authored and checked in Claude Code (no API calls), ASCII pictures per example (trees, grids, walls, bars) drawn by
code in a code block under that example (speech skips code blocks), tree / linked-list signatures name the node and a
constraint says how examples write them, and no company tailoring: problems are shown as written (decided
2026-12-17, so a coding round's kickoff makes no LLM call).
- `server/authoring/`: `coding_sources.json` (the 62 approved: 18 Easy, 32 Medium, 12 Hard), `batches/batch1-6.py`
  (the source; `python -m authoring.write_batch batchN` writes `problems/cb-*.json` + `cb-*.md` briefs),
  `drawing.py` (draw_tree / draw_grid), `check_bank.py` (free: solve vs brute on the examples + 300 random inputs,
  the blind reader's solution too, explanation rambling check; `--self-test`, `--blind-packet`), `blind/` (a fresh
  subagent's solutions from the statement and example inputs only, plus rules it had to guess).
- Result: all 62 pass; every blind solution agrees; 2 guessed rules were found and fixed (Word Search letter case;
  "deleting exactly one" wording). Every explanation was compared with its computed result by hand (1 fixed).
- Output: `authoring/coding_bank_review.md` (what to read) and `authoring/coding_bank.json` (rendered text +
  computed results, for the seed). Edit the batch files, not the review file: it is rewritten on every run.
**Next action:** user reviews the 62; then Phase 2 (seed them as bank questions with no role pairing).*

*2026-12-16: **Coding-round A/B test DONE** (branch `coding-question-pipeline-parts-a-b-test`, uncommitted; the app is
unchanged). Question: do the baseline's mistakes come from one prompt doing too much? `evals/variants.py` has A =
today's single writer call with `thinking="medium"`, and B = the same guidance split into plan -> write -> solve
and explain, also thinking. 24 coding rounds each, judge cost $0.32. `evals/compare.py` (free) prints the table.
Baseline / A / B:
- **Questions with a false explanation** (hand-checked, versions hidden for A and B): 13 of 46 / 3-6 of 48 (3 are
  borderline) / 3 of 48.
- **Outside the level's band:** 19 of 46 / 15 of 48 / 15 of 48: no clear change. Senior second questions above
  Medium: 0 of 8 / 2 of 8 / 4 of 8.
- **Repeats a recent problem:** 9 of 46 / 2 of 48 / 0 of 48. **Recent technique:** 25 of 46 / 10 of 48 / 3 of 48.
- **Wrong results** (by hand): 3 of 92 / 2 of 96 (plus 1 ambiguous task) / 3 of 96. No change: the same checker
  settles them in every version.
- **Explanations over 2 sentences or rambling:** 2 of 92 / 6 of 96 / 0 of 96. B always uses the checker's explanation.
- **Cost:** Gemini output tokens 55k / 100k / 138k; median seconds per round about 5-6 (estimated from the log) /
  13.7 / 15.4 (slowest 34.8).
Reading: thinking explains most of the gain. B isn't measurably better than A on the three main measures fixed
beforehand; it is better on repeated techniques, a secondary one.
- **The DB's coding `question_guidance` is older than `data/questions.json`** (it still asks for the signature and
  constraints inside the text). All three versions ran on the DB wording. Re-seeding is a separate change to make.
**Next action:** user to choose the fix. Recommended: thinking on, plus always using the checker's explanation, then
firmer difficulty guidance, each compared with run A.*

*2026-12-16: **Question evals, Phase 2 (baseline) DONE** (branch `prompt-evals`, uncommitted). `evals/jobs.json`
(4 invented companies x 3 levels), `generate.py` (real `generate_round`, one simulated candidate per level with
history), `score.py` (judge + markdown report; `--report-only` is free). Run: 24 coding rounds, 12 design
questions; judge cost $0.17. Full report: `server/evals/runs/baseline-report.md` (gitignored). Hand-checked rates:
- **Explanations:** 13 of 46 questions show a false one (14 flagged, 1 rejected by hand). 9 sit beside a right
  result, which `check_examples` never looks at; the other 4 were written by the checker itself.
- **Results:** 3 of 92 wrong (a 4th flag had several valid answers). The writer got 19 wrong; the checker fixed 18,
  left 1 wrong, and broke 2 that were right.
- **Difficulty:** 0 of 8 senior second questions are above Medium; 6 of 16 entry questions are Medium.
- **Variety:** pairs differ (22 of 23), but 9 of 46 repeat a problem from that candidate's last 10 questions, and
  hash-map + intervals + monotonic-stack + two-pointers are 34 of 46.
- **Statements:** 13 of 46 flagged for a missing rule, mostly whether touching intervals overlap; some are nitpicks.
- **System design:** all 4 mid questions read as senior, and only 1 of 4 senior questions was rated above its mid
  version. All 12 spell out requirements. These judge labels were not calibrated, only read through by hand.
- **Other:** 1 of 24 coding rounds failed to generate; one round's titles ended in ", Type: coding".
**Next action:** Phase 3: pick the fixes with the numbers above, then re-run and compare with the baseline.*

*2026-12-15: **Question evals, Phase 1 (test the judge) DONE** (branch `prompt-evals`, uncommitted). New
`server/evals/`: `judge.py` (OpenAI `gpt-6.1-terra` at medium effort labels a coding question; it never sees the
job level or the writer's technique), `run_code.py` (runs the judge's Python solution in a restricted process,
so example results are computed), `checks.py` (free text rules), `golden.json` (the 12 stored coding questions
since 2026-10-27, hand-labelled) and `calibrate.py`. Results land in `evals/runs/` (gitignored).
Labels reviewed. Difficulty is LeetCode's scale (1 Easy, 3 Medium, 5 Hard), which fixed Sliding Window
Minimum (3 -> 5). Calibration, 24 calls, $0.040: every known false explanation, broken example and leaked
method caught, no false alarms on those; difficulty 11/12. Misses: one self-correcting explanation not called
rambling (it was flagged false), and Edit Distance rated 5 (we label it 3-4; LeetCode moved it Hard -> Medium,
so a re-rated problem may get its old rating). Terra high and `gpt-6.2-sol` medium were no better overall.
**Next action:** Phase 2: `jobs.json`, `generate.py`, `score.py` and the baseline (coding + system design).
No prompt changes until it's reviewed.*

*2026-12-14: **Job-interview kickoff no longer writes grading briefs** (branch
`further-backend-optimizations`, uncommitted). Job kickoff took 10-15s; the round call wrote every
question AND a multi-hundred-word brief each, and only the grader reads briefs. Now `round_agent` writes
questions only (max_tokens 8000 -> 4000); a coding question carries a short hidden `approach` (optimal
approach + complexity) before its examples, keeping the reason-before-examples order the brief used to
give (validated: required for coding, empty otherwise). Briefs come from the new `round_brief_agent` /
`generate_round_brief` (simulation.py), one call per question, concurrently, in
`_write_missing_briefs` (routers/interviews.py): run as a FastAPI `BackgroundTasks` task after the
kickoff response (Job interviews only), and again at the top of `/api/scorecard` as the fallback (one
SELECT when nothing's missing). Data layer: `list_unbriefed_round_questions` +
`save_reference_brief` (INSERT ... ON CONFLICT DO NOTHING, so both callers can race) in
tools/interview.py; `_insert_generated_questions` no longer writes briefs. A brief that still fails is
logged (`uvicorn.error` warning) and graded rubric-only, as `grade_one` already allows. No schema or
client change.
Verified free: `import api`; the output schema; against the dev DB (read-only), an existing Job interview
lists nothing missing, Practice/unknown list nothing, ON CONFLICT leaves an existing brief untouched;
stubbed helper: concurrent calls, one failure logged while the other saves, empty list = no LLM call.
**Next action:** live check with `PERF_LOG=1` (~10 grader-model calls): one coding and one behavioral Job
round; compare `round_generate[...]` latency/output tokens with before, confirm `round_brief_generate`
lines land after the response, read one brief of each kind, then grade one and confirm no extra brief
calls at scorecard. Confirm 4000 max_tokens fits a two-question coding round.*

*2026-12-07: **Spoken turns are one request** (branch `merge-transcribe-answer`, uncommitted; latency
TODO 2). New `POST /api/answer/voice` (multipart: `interview_id`, `fields` = `TurnFields` as JSON,
`audio`) transcribes the recording and loads the interview AT THE SAME TIME (`asyncio.gather`), then runs
the same turn as `/api/answer`. That route is now `_check_turn` (404/403/409s) + `_run_turn` (prepare,
LLM, `_finish_turn`, perf log), shared by both. Response `{text, reply}`: `reply` is null for a silent
recording (no LLM call; a timed interview's clock still saves), and any failure after STT returns
`detail: {message, text}` so the words aren't lost. STT moved to `routers/common.py`
(`transcribe_audio`, `get_openai_client`, `STT_MODEL`); `/api/transcribe` stays only for a timed
interview's last recording (it goes to `/final-answer`, no LLM). Client: `useVoiceTurn` hands back the
recording (`onRecorded`) instead of transcribing; SessionPage's `handleSend` (typed) and `handleRecorded`
(spoken) share `runTurn`, which adds the candidate's line as pending for a recording and fills it from the
response. Text mode's "Transcribing…" button label is gone.
Expected gain: one round trip plus the ~0.9s local state load hidden behind STT (less once the backend
sits in Supabase's region). Verified free: stubbed route checks (overlap ~0.33s for two 0.3s stubs, 422
before any STT, silence, timed-silence clock, 404/403/409/502 carry the text, typed `/api/answer` and
`/api/transcribe` unchanged, 401); `npx tsc` + `vite build` clean.
**Next action:** a live voice interview with `PERF_LOG=1` (compare `answer/voice: stt_and_load` + the
`answer:` line against the old transcribe + answer numbers), one silent recording, one timed interview
running out mid-recording, and a coding / system-design turn spoken with changed code or diagram.*

*2026-12-03: **Streaming TTS on Gemini** (uncommitted). Replaces OpenAI `tts-1`, which shuts down
**2027-01-06** with every other `/v1/audio/speech` model, and starts the voice while it downloads.
`/api/tts` streams `gemini-3.8-flash-lite-tts` as raw PCM (24 kHz, 16-bit mono) and waits for the first
piece before responding, so a failure is still a 502. The client reads pieces inside the RTK
`responseHandler` (no raw fetch) and plays them with `client/src/voice/pcmClip.ts`. The engine setting
`"openai"` is now `"neural"` (a saved `"openai"` still loads as neural).
Measured: first audio 0.46-0.76s vs 3.2-3.9s for the whole clip (3 calls, 393 chars, straight to Gemini);
1.17s through the route on a cold server, 0.7s of it one-time client setup. Was 2.4-4.2s buffered.
Verified free: route errors with a stubbed client, and the real hook + player in headless Chrome against a
fake server (gapless joins, remark -> question, 502, dropped connection, stall, barge-in, blocked autoplay).
**Next action:** one short live voice interview with `PERF_LOG=1`, a turn in Firefox/Safari, and pick the
voice by ear (`TTS_VOICE` in `server/routers/audio.py`). At deploy, confirm the host doesn't buffer `/api/tts`.
**Deadline to track:** the interviewer model `gemini-3.1-flash-lite` shuts down **2027-05-07** (replacement:
`gemini-3.5-flash-lite`).*

*2026-11-25: **`api.py` split into FastAPI routers** (branch `code-cleanup-and-tests`). `api.py` (2,068
lines) is now a ~130-line shell (lifespan, CORS, `include_router(..., prefix="/api")`). Routes moved
verbatim to `server/routers/`: `interviews` (start / answer / final-answer / scorecard / history /
claim / resume), `audio` (transcribe, tts), `vocab` (roles, levels, question + round types), `jobs`,
`questions` (bank, custom questions, `PUT /profile/questions`), `profile` (profile, avatar,
dashboard), `background` (experiences, projects, skills, `/skills`, resume parse). Each holds its own
models; `routers/common.py` has `envelope_result` + `owned_job` (were `_`-private, now shared).
Verified free: the OpenAPI schema is byte-identical to before apart from the new per-router `tags`
(33 paths, 46 operations), no unused imports, and every route still 401s without a token.
**Next action:** a quick click-through with `fastapi dev api.py` (start + answer one turn), then the
rest of the code-cleanup list (stale SCAFFOLD/TODO comments, tests + CI).
**SessionPage split, Phase 1 DONE** (same branch): the inline subcomponents moved verbatim to
`components/session/` (`VoiceColumn`, `ParticipantCell`, `TextColumn`, `RightRail`) plus a new
`SessionHeader` (owns the tour state). `micLabel` -> helpers.ts, the `Line` type -> `TranscriptLine` in
constants.ts. SessionPage 1,220 -> 715 lines; `tsc` + `vite build` clean, not yet tried in a browser.
**Phase 2 (proposed, not started):** pull SessionPage's state clusters into hooks (code workspace,
diagram workspace, transcript ids/reveal, browser-voice auto-pick).
**Smart voice mode REMOVED, Phase 1 (client) DONE** (same branch). Voice is manual tap-to-start /
tap-to-stop & send for every question. Gone: Silero VAD (`@ricky0123/vad-web` uninstalled,
`useVoiceActivity`, `scripts/copy-vad-assets.mjs`, `public/vad/`, the VAD constants + the
predev/prebuild hooks), the "still there?" auto-submit countdown + its keypress effect, the smart/manual
toggle + its tour step, mic auto-arm after the AI speaks, `defaultVoiceMode`, and `allows_smart_voice`
on the client's `PlanQuestion`. `useSmartVoiceTurn` -> `useVoiceTurn`. KEPT: the hark speaking
indicator and the "check your mic" no-input prompt. Voice->text mid-recording still discards the
recording. `tsc` + `vite build` clean; not yet tried in a browser.
**Phase 2 (backend) DONE 2026-11-27:** migration `f7b9d1e3a5c8` (Revises `e5a7c9b1d3f6`) drops
`question_types.allows_smart_voice`; removed from `models.py`, `seed.py`, `data/questions.json` and `plan_question` in `tools/interview.py`. Run `alembic upgrade head` to apply.*

*2026-11-18: **Google OAuth sign-in / sign-up.** Code DONE, type-checks clean; **not yet run**: needs
the dashboard config + migration below. Supabase `signInWithOAuth({ provider: "google" })`; the first
Google sign-in creates the account, so the same button is on Login and Signup. FastAPI unchanged (same
Supabase JWT).
- `GoogleSignInButton` (new): `redirectTo = origin + path`; Login passes `from` so "return to where you
  were" survives the round trip. The dead GitHub stub was removed.
- Name: Google sets `full_name`/`name`, not our `display_name`. New `displayNameOf()` (helpers.ts) falls
  back through them at the greeting / nav / initials sites; `deriveName` splits it for the Account card.
- `UserSettingsPage` hides the Password card for accounts with no "email" identity (`hasPasswordSignIn`).
- Migration `e5a7c9b1d3f6` (renumbered from a duplicate `c4e6a8b0d2f3`): the profile trigger COALESCEs display_name -> full_name -> name. **Not applied.**
- **Next:** (1) Google Cloud OAuth client (Testing mode, you as test user; JS origin
  `http://localhost:6173`; redirect URI `https://<ref>.supabase.co/auth/v1/callback`); (2) Supabase:
  enable Google + paste ID/secret, Site URL + Redirect URLs `http://localhost:6173/**`; (3) `alembic
  upgrade head`; (4) browser test: new Google user, deep-link return, linking to an existing email user,
  cancel on consent. At deploy: add the prod origin in both places and publish the consent screen.

*2026-10-31: **Dashboard "Getting started" for new users** (branch `prefill-signup-flow`). A brand-new
account used to land on empty boxes. **Phase 1 (backend) DONE:** migration `b3d5f7a9c1e2` adds
`profiles.onboarding_dismissed_at` (NULL = showing) and backfills existing profiles to now(), so only new
signups see it. `GET /api/profile` returns `onboarding_dismissed`. `PATCH /api/profile` takes
`onboarding_dismissed: bool` (true stamps it, keeping the first time; false clears it). No new endpoint:
a bool can't collide with the None = don't-touch convention. Verified free against the DB.
**Phase 2 (client) DONE, type-checks clean:**
- `GettingStartedCard` (+ `OnboardingStepRow`): what the app does, then 4 steps that tick off from data
  the app already fetches (`useOnboardingSteps` in hooks.ts): default role/level · any background ·
  a job or a saved question · a graded interview. "Hide" PATCHes the flag. All done reads "You're all
  set." and stays until hidden.
- `DashboardPage`: the checklist shows while not dismissed. With no graded interview yet, a one-column
  first-run layout (resume banner, checklist, and Start a job interview once there's a job or the
  checklist is hidden) replaces the empty Past interviews / question bank / signal panel. On first load
  the normal layout shows until the interviews query answers. Every dashboard card is a text-free
  skeleton (headings, labels and table headers are bars too) on every fetch, not just the first, via
  `isFetching`. The shared tables' headers do the same on the Interviews, Job and Questions pages.
- `AppNav`: a "Getting started" button (NeedHelpButton) on every page clears the flag and goes to "/".
- The Interviews page's "New interview" button is gone (it pointed at a dashboard card a new user may not
  have). `SimulationKickoff` is also on the Jobs page, above the search and table, so job interviews start
  from Jobs and practice ones from Questions.
- `DASHBOARD_ROWS` moved to constants.ts so the hook shares the dashboard's cached interviews query.

**Bug fixed alongside it:** signing out and into another account on the same tab showed the first
account's dashboard, because the RTK Query cache (keyed by endpoint + args, not user) survived sign-out.
`AuthProvider` now calls `resetApiState` when the user ID changes (not on token refresh), and
`IdentitySync` clears the avatar slice on unmount. Type-checks clean, not yet tried in a browser.

**Next action: browser pass.** Sign out of one account and into another: nothing from the first should show.
Then set your `onboarding_dismissed_at` to NULL (or sign up fresh):
- the one-column view with 0 of 4; each step ticks as you set a default, add a role, save a question/job
- finish an interview: the two-column dashboard returns
- Hide holds after reload; the nav button brings it back from any page*

*2026-10-29: **Resume import** (branch `new-account-and-resume-prefill`). Upload a resume on the Profile
page and get pre-filled roles, projects and skills to review; nothing is saved until the candidate confirms, and the
file itself is never stored. **Phase 1 (backend) DONE:** `server/resume_import.py` + `POST
/api/profile/resume/parse` (wallet-gated, 5 MB cap, type sniffed from magic bytes: `%PDF-` / `PK`). A PDF
goes to Gemini through the **Files API** and is deleted in a `finally` (Gemini's 48h TTL is the backstop).
A .docx is converted to text with `python-docx` (new dep) and sent inline. Skills: a ~200-slug `Literal`
enum in the schema is a Gemini 400 (20 passes), so the prompt asks only for common named technologies by
canonical name. `match_vocab_skills` then cross-checks them against the vocab with
`functions.skill_key`, against both name and slug. Verified: free (7 route rejections, no key collisions in
the vocab) and 3 live flash-lite runs (PDF, .docx, non-resume). Roles and dates were right, with no
leftover Gemini files. The skills misses were model wording, like "Spring Framework" vs. our "Spring".
**Projects** were added after that (name, url, description; same caps as ProjectBody). `project_url`
adds a missing https:// and lowercases the scheme, and drops non-web links. 2 more live runs (PDF +
.docx) got all 3 sample projects right, with links normalized.
**Phase 2 (client) DONE, type-checks clean:**
- **ResumeImportCard** (above Experience on the Profile page) uploads the file, with the privacy line
  "Your resume is not saved after it is uploaded."
- **ResumeReviewModal** is one RHF form with three sections:
  - roles (`ImportedRoleFields`) and projects (`ImportedProjectFields`), each a `useFieldArray` with
    include checkboxes, rules that only apply to checked rows, likely duplicates starting unchecked,
    and free-slot caps
  - skills (`ImportedSkillsField`): a react-select multi of only the NEW skills; Add PUTs saved + kept,
    capped at MAX_SKILLS in total
- Defaults come from `buildResumeDrafts` (helpers.ts), built once. On a partial failure the saved
  entries leave the form and the failed ones stay with the reasons.
- The planned importedSkills slice was dropped: skills are reviewed in the modal instead.
- Backend: imported roles now carry `current`, since `end: null` alone can't tell current from undated.
- **5-page cap** (`RESUME_MAX_PAGES`, checked before any upload or LLM call; 400 with the count):
  - a PDF gets an exact count via `pypdf` (new dep), from the page tree with no text extraction;
    password-protected and corrupt PDFs are rejected too
  - a .docx is rejected if Word's saved count (`docProps/app.xml <Pages>`) is over 5 OR its text is
    over 2,500 words (5 x 500), since the saved count can be missing or stale
  - verified free (one stray flash-lite call from a test bug, since fixed)

**Next action: browser pass.**
- PDF and .docx upload, edit/uncheck, then Add; the Experience/Projects/Skills cards refresh
- re-import the same file: duplicates start unchecked, and saved skills aren't offered
- a .png is rejected client-side; a non-resume shows the "couldn't find" toast
- the caps hold with 14 saved roles*

*2026-10-26: **Underspecified coding statements** (branch `coding-example-question-vagueness`). A generated
"shortest valid window" problem never said what made a window valid. `check_examples` guessed a rule and
agreed with the writer, so the problem went out. Fixes in `simulation.py`: the writer's `text`/`explanation`
descriptions now require exact conditions and no hedged explanations. `_CheckedExamples.missing_rule` lets
the checker report a gap instead of filling it. `generate_round` rewrites the round once with the missing
rules as feedback, and keeps and logs a second miss rather than failing the kickoff. Verified with the
checker only (2 calls): the original statement was flagged and the same problem with its rule written out
passed. Also: example explanations (writer's and checker's) gave the method away ("sorting the intervals ...
comparing the second interval's start to the first's end"). Both `explanation` descriptions and the checker's
instructions now ask for WHY the result is correct, never HOW to compute it. The checker was verified with 1
call; the writer's explanations were not tested separately. **Next action:** a few live coding-round
generations, watching PERF_LOG for `underspecified` and reading the explanations for leaked techniques.*

*2026-10-21: **Interview time limit** (branch `time-limit-mode`). A per-interview limit picked at kickoff
(15/30/45/60 min, `TIME_LIMIT_MINUTES` in api.py), and the clock runs only during the candidate's turn.
**Phase 1 (schema + backend) DONE:** migration `a1c3e5f7b9d0` adds `interviews.time_limit_seconds` (NULL =
untimed) + `time_used_ms`. `/api/answer` takes a client-measured `turn_ms`, clamps it to what's left, and
writes it on every exit, returning 409 once time is up. New `POST /api/interviews/{id}/final-answer` records the
in-progress answer with no LLM call and marks the interview done. Answer prep is shared via `_prepare_answer`.
Resume returns the limit + time used. Verified free (no LLM): clamping, time-up, final answer, untimed unaffected.
**Phase 2 (client) DONE, type-checks clean:** a `TimeLimitSelect` on the Practice kickoff, the dashboard job
kickoff and the Job page; `useTurnCountdown` (hooks.ts) runs only while `!preparing && !speaking` and sends
`turn_ms` with each answer. `handleTimeUp` in SessionPage stops the mic or sends the draft, then
`/final-answer` → `/scorecard`. The header shows `CountdownClock` for timed interviews and **no clock at all
when untimed** (`useElapsedClock` removed).
**Next action: browser pass.** Check that the clock pauses on the interviewer's turn, that time running out
mid-draft (text) and mid-recording (voice) gets graded, that a refresh then resume continues the clock, and
that an untimed interview is unchanged.*

*2026-10-16: **Coding-round variety** (branch `increase-coding-question-variety`). Job coding rounds kept
producing an intervals problem, then a graph problem. Causes: the coding `question_guidance` used
`mergeIntervals(...)` as its example signature, and every generation was stateless. Fixes: neutral
signature placeholder + a generic "different techniques, less obvious than the domain suggests" rule
(re-seeded); `list_recent_round_questions` (tools/interview.py) feeds the candidate's last 10 plan
questions of that round type into `generate_round` as RECENTLY ASKED; a `technique` field generated
first (not stored, PERF_LOG-logged). 4 live runs: no intervals/graph repeats, but run 4 reused run
1's exact problem and monotonic stack appeared twice in a row. The history feed is gated by
`round_types.avoids_recent_questions` (migration `f3a5c7e9b1d2`): on for coding + system design, off
for behavioral, whose fixed structure should repeat. Next action: decide whether to tighten
the history instruction or store `technique` on the question.*

*2026-10-15: **Question titles** (branch `question-title-and-unused-column-cleanup`). `questions.title`
(NOT NULL, migration `c4e6a8b0d2f3`, backfilled: authored titles for the bank, cut-down text for
generated/user-written rows). Generated rounds write a title; the custom-question form requires one.
The Questions table shows title + a one-line text preview; the delete modal and scorecard cards show
the title. Next action: browser pass, and one live round generation to check LLM-written titles.*

*2026-10-12: **Candidate background** (Profile page roles, projects and skills, fed into behavioral interviews).
Phases 1 (schema + API), 2 (client) and 3 (background in behavioral interviews) are done on branch `profile-page`; a browser pass is pending. See the 2026-10-12 section at
the end.*

*Last updated 2026-10-01. Phases A–F all ✅; Phase G (production hardening & deploy) is still
ahead. Interview simulation (Sim Phases 1–4), the simulation dashboard, and the Job vs Practice UI
copy are in. **Latest (branch `addressing-interview-latency`): voice-turn latency Phase 1. Added
PERF_LOG-gated per-stage timing, turned interviewer thinking down to minimal, and moved STT to
`gpt-transcribe`. The timings showed the DB was the bottleneck (selectin cascade), now fixed with
column-query loads + a one-transaction `commit_turn`. The same cascade was then removed site-wide
(models are `lazy="raise"` + per-query `selectinload`; pages went from 5-10s to ~1s). Next action =
click through every page to confirm, then the latency TODOs (streaming TTS, merged
transcribe+answer); see the 2026-10-01 section at the end.** Grading batch 2 is still pending (2026-09-30
section). Recent post-F work is logged in dated `###` sections at the END of this file.*

### Phase A — ✅ COMPLETE (all verified against the live Supabase DB)

- **`server/db/` package.** `engine.py` (async engine, `AsyncSessionLocal`, `get_session`),
  `models.py` (**15 tables**), `seed.py`, `migrations/` (Alembic, async template).
- **Schema decisions** (the long design pass — reasoning is in `models.py`'s module docstring, and
  summarized in the `db-schema-conventions` memory):
  - Every table: autoincrement int `id` + a `slug` natural key. Sole exception: `profiles.id` IS the
    Supabase auth UUID, so RLS policies are `auth.uid() = id` / `= profile_id` with no subquery.
  - **"Interview", never "session"** — table `interviews`, HTTP field `interview_id`,
    `interview://{id}` resource. "Session" = a SQLAlchemy DB session only, always the variable `db`.
  - Normalized hard: `levels`, `question_types`, `tags` (+`question_tags`), `rubric_dimensions`,
    `scorecard_entries`, `scorecard_entry_scores` are all tables. Scorecards don't copy role/level.
  - `interviews.message_history` is the ONLY JSONB column left (pydantic-ai owns that shape).
  - `Interview.asked_question_ids` is derived from turns + current question, not stored.
  - `TimestampMixin` (`created_at`/`updated_at`) on every table; `turns.at` became `created_at`.
  - `turns.question_id` is a REAL FK now — the client-driven flow means the model can't invent ids,
    so `parent_question_id` in `api.py` is dead code that retires with the JSON store.
- **Migrations applied:** `edc507e08778` (initial schema) and `3bf1a2d6fb29` (hand-written: the
  `auth.users` → `profiles` trigger + the cross-schema FK Alembic can't autogenerate).
- **Seeded** from `questions.json`: 2 roles, 5 questions, 3 levels, 4 question types, 9 tags,
  8 rubric dimensions. `python -m db.seed` is idempotent (get-or-create by slug).
- **`server/tools/questions.py`** — rewritten to Postgres, all bodies filled in and verified
  (`next_question` / `get_question` / `list_questions` / `get_rubric` / `list_roles`).
- **`server/tools/interview.py`** — NEW, replaces `tools/session.py` (deleted). Filled in + verified:
  `create_interview`, `get_interview`, `load_interview_state`, `save_interview_state`,
  `record_answer`, `save_interview_summary`. All bodies are `async def` now.
- **`server/mcp_server.py`** — async wrappers, `interview://{interview_id}` resource,
  `save_interview_summary`. Full MCP round-trip verified (all 3 tools + all 4 resources).
  Deliberately NOT registered: `create_interview`, `load_interview_state`, `save_interview_state` —
  backend bookkeeping the model has no business calling; `api.py` imports them directly.

- **THE BACKEND STOPPED BEING AN MCP CLIENT OF ITS OWN SERVER** (design change made mid-rewrite,
  not in the original plan). `api.py`/`grading.py` were calling `direct_call_tool` / `read_resource`
  / `get_prompt` — a stdio round-trip to a subprocess of this same repo, plus a `json.loads`, to
  reach local Python functions. That indirection was earned in Phase 3, when the MODEL called those
  tools (MCP is how a model reaches a capability); the client-driven rewrite removed the model from
  that path, leaving transport with nobody on the other end. Now direct imports.
  - **New `server/prompts.py`** — `behavioral_interview` / `evaluate_answer` as plain functions, so
    the templates are importable without a transport. This is the same "bodies in a module,
    registration is thin" split `tools/*` always had; prompts were the one thing that never got it.
  - `mcp_server.py` prompts are now thin wrappers delegating to it. **The MCP surface is unchanged**
    (`--list` verified: 3 tools, 4 resource templates, 2 prompts) — it's now for EXTERNAL clients
    (Claude Desktop, `mcp_client_demo.py`), which is what an MCP server is actually for.
  - `grade_one` lost its `toolset` parameter; it no longer needs a running MCP client, so
    `python grading.py` is a plain smoke test.
  - `api.py`'s lifespan no longer starts the MCP subprocess. It now disposes the DB pool on shutdown.
- **`server/api.py`** — rewritten. `SESSIONS` dict gone; `POST /api/interview` (renamed) does
  `create_interview` + `save_interview_state(current_qid=...)`; `/api/answer` does load → run →
  write back with `ModelMessagesTypeAdapter` round-tripping `message_history`; `session_id` →
  `interview_id` across the contract; `parent_question_id` + the `questions://` fetch that fed it
  **deleted** (the FK makes invented ids impossible, so the workaround has nothing to work around).
  Added a 409 guard on an already-`done` interview — newly possible now that `done` outlives the process.
- **`client/src/api.ts` + `App.tsx`** — renamed (`startInterview`, `interview_id`, `interviewId`,
  `InterviewResponse`, `POST /api/interview`). `npx tsc --noEmit` clean.
- **`mcp_client_demo.py`** — un-broken (`save_interview_summary`, `interview_id`), with a note that
  a made-up id now returns an error envelope instead of silently creating a JSON file.

- **All three `/api/answer` write-backs filled in** (follow-up / advance / end), completing the
  load → run → write-back cycle. The rule they follow: **every exit path writes `message_history`
  back**, because a `return` that skips `save_interview_state` silently discards the turn the model
  was just paid for — the one new failure mode this design introduces.

**Verified live, end to end:**
- `POST /api/interview` writes a correct `interviews` row; bad role → 400; unknown interview → 404.
- **A full interview to exhaustion**: 8 turns grouped `{be-1: 3, be-2: 2, be-3: 3}` — follow-ups kept
  `current_qid` pinned, advancing reset the probe budget, the end branch set `done=True` and left
  `current_qid` on the last question. A further answer → 409. The scorecard folded 8 turns into
  exactly 3 grades. `asked_ids` derived correctly with no list to keep in sync.
- **Killing the backend mid-interview, restarting it, and posting again continues the same
  conversation** (history grew 3 → 6 entries, the reply was context-aware) — the point of the phase.
- A full run through the **SPA** works against the renamed API.

**Known-and-deferred, not gaps:** `/api/scorecard` grades and returns but does not persist a
`scorecards` row, and `save_interview_summary` is implemented + registered but never called by the
app. Both are **Phase C** — they only become observable once there's a History view to read them
back, which needs Phase B's `user_id` to scope. Marked `(Phase C)` in `api.py`.

**Optional hardening (Phase G, inherited from the scaffold):** none of the `save_interview_state`
calls check the returned `{"ok": ...}` envelope. If the `current_qid` lookup in the advance branch
ever missed, the candidate would see the next question while the row still pointed at the old one,
and the following answer would file under the wrong question. Can't realistically happen today
(`q["id"]` comes from `next_question`, reading the same DB).

### Phase B — ✅ COMPLETE (verified end to end against live Supabase)

**Backend — identity.**

- **`server/auth.py` (new).** This project signs tokens **asymmetrically (ES256)**, with public keys
  at `<SUPABASE_URL>/auth/v1/.well-known/jwks.json` — so the backend holds **no auth secret at all**;
  `SUPABASE_URL` is the only env var it needs. (Legacy Supabase projects use a shared HS256 secret,
  which every verifier could also *sign* with. Ours can't.)
  - `decode_supabase_jwt` — `PyJWKClient` (cached, `lifespan=300`) + `jwt.decode` checking signature,
    `exp`, `aud="authenticated"`, `iss=<SUPABASE_URL>/auth/v1`. `algorithms=["ES256"]` is a security
    control, not a hint.
  - `require_user` — FastAPI dependency, `HTTPBearer(auto_error=False)` so BOTH "no header" and "bad
    token" give **401** (not FastAPI's default 403). `PyJWKClientConnectionError` → **503**, and it
    must be caught **before** the `PyJWTError` catch-all — it's a subclass, so the reverse order makes
    it dead code and reports a Supabase outage as "invalid token".
  - `require_ownership(row_profile_id, user_id)` → **403**. Compares as strings (the row gives a
    `uuid.UUID`, the JWT a `str`); a `None` owner (pre-Phase-B row) is also 403.
- **`requirements.txt`: `pyjwt[crypto]`.** Bare PyJWT is HMAC-only and dies on ES256 with
  `MissingCryptographyError`; `cryptography` was in the venv only as a transitive dep of
  Authlib/google-auth — i.e. by luck, which would have broken a clean Phase G deploy.
- **`server/api.py`** — `Depends(require_user)` on all four routes. `/api/interview` threads
  `profile_id=user_id` into `create_interview`. `/api/transcribe` is gated to protect the **wallet**,
  not data (an open Whisper proxy is a stranger billing your `OPENAI_API_KEY`).
  - **Guard order, and it matters: exists (404) → owns (403) → state (409).** Ownership before the
    existence check reads `state["profile_id"]` off a not-found envelope → `KeyError` → 500 instead of
    404. And ownership is checked **before `turn_agent.run`**, so a stranger's request costs one
    indexed SELECT rather than tokens.
- **`server/tools/interview.py`** — `create_interview(..., profile_id=None)` (optional, so the
  `python -m tools.interview` smoke test still runs). `load_interview_state` returns `profile_id`
  **raw**; `get_interview` returns it **stringified**, because that dict is also the `interview://`
  MCP resource payload and crosses a JSON boundary.

**Backend — RLS** (migrations `a98eeeef7b99` + `ebbeeba4648a`, both applied).

- **It is defence in depth, NOT what protects users today.** FastAPI connects as `postgres`
  (`BYPASSRLS`), and even without that a pooled connection carries no per-user identity — `auth.uid()`
  reads a claim **PostgREST** sets per request, so on our connections it would be NULL and every
  owner-scoped policy would deny *everything*. The real control is `require_ownership`. The policies
  guard the **other door**: PostgREST + the anon key, which ships in the JS bundle.
- Tables are grouped by **access rule, not content** — the rename from `BANK_TABLES` to
  `PUBLIC_READ_TABLES` was prompted by a real near-miss:
  - `OWNED_TABLES` — `EXISTS (...)` subquery walking the FK chain back to `interviews.profile_id`
    (1 hop for `turns`/`scorecards`, 2 for `scorecard_entries`, 3 for `scorecard_entry_scores`).
  - `PUBLIC_READ_TABLES` — `FOR SELECT TO authenticated USING (true)`, no write policies.
  - `GRADER_ONLY_TABLES = ["reference_briefs"]` — **RLS on, no policy = deny-all.** Briefs are the
    Phase E *answer key*; a read policy would let any signed-in user fetch the model answer before
    answering. It's structurally bank data, which is exactly why a content-shaped constant name
    quietly answered a security question.
- `(SELECT auth.uid())`, not bare `auth.uid()` — an InitPlan evaluated once per query instead of once
  per row (Supabase's `auth_rls_initplan` lint).
- `ebbeeba4648a` covers `alembic_version`, which no model describes but PostgREST still serves.
  Alembic keeps working because a table's **owner** is exempt from its own policies unless
  `FORCE ROW LEVEL SECURITY` is set.

**Frontend** — added `@supabase/supabase-js`, `react-hook-form`, and **`react-router` v7** (v8 requires
React ≥19.2; this app is React 18, and npm 6 doesn't enforce peer deps, so it installed silently).

- `src/supabase.ts` — one client for the process, **auth only**; throws at startup if the `VITE_` vars
  are missing. It owns the session (localStorage + background refresh).
- `src/auth/AuthProvider.tsx` — the session **mirror**: `getSession()` once (the page-refresh case) +
  `onAuthStateChange` (the everything-else case, including other tabs), with a `loading` flag. React
  mirrors what it renders; **the access token is never copied anywhere.**
- `src/auth/LoginPage.tsx` / `SignupPage.tsx` / `ProtectedRoute.tsx` — signup passes
  `options.data.display_name`, which is precisely what the `3bf1a2d6fb29` trigger reads out of
  `raw_user_meta_data`, so a name typed in the form reaches `profiles` with no API involvement.
  `ProtectedRoute` checks `loading` **before** `session`, or every refresh flashes the login page.
- `src/main.tsx` — `<Provider>` → `<BrowserRouter>` → `<AuthProvider>` → `<Routes>`; public
  `/login` + `/signup`, protected `/` behind the layout route.
- `src/api.ts` — `prepareHeaders` calls `supabase.auth.getSession()` **per request** (it refreshes an
  expired token on the way, which a cached copy could not), and `baseQueryWithReauth` reacts to a 401
  by forcing `refreshSession()`, retrying **once**, and otherwise `signOut()` — letting the mirror and
  `<ProtectedRoute>` do the redirect, so this module never learns that routes exist.

**Verified live:** signup creates the `profiles` row via the trigger; a full SPA interview runs and
`interviews.profile_id` is populated; no header → 401; garbage token → 401; unknown id → 404; and the
one that only runs under attack — **a second account against the first account's interview → 403 on
both `/api/answer` and `/api/scorecard`**, with no LLM call and no `turns` row written. Anon-key GETs
against PostgREST return `[]` for `reference_briefs`, `alembic_version` *and* `questions` (the bank is
`TO authenticated`; a public "sample question" page would mean adding `anon` to that one loop).
This also closes Phase A's last open check.

**Open (small, not blocking):** no sign-out control in the UI yet (`App.tsx` TODO — `useAuth()` gives
`session.user.email` + `signOut`; no navigate needed, the mirror handles it); optional localStorage
mirror of `draft`/`interviewId` so a dropped session doesn't eat a half-typed answer; cosmetics in
`SignupPage.tsx` (green box with red text, unused `React` import).

### Phase C — ✅ COMPLETE (migration applied + follow-up transcript verified live)

*Branch `list-interview-history-and-scorecard`. History list + detail done; the follow-up-transcript
open-turn model added on top. Migration `f3b9c1d5a7e2` **applied to the live Supabase DB**, and the
transcript was verified to show the actual follow-up probes (not the repeated bank question). Client
`tsc --noEmit` clean; all server modules import clean; alembic chain valid.*

**Naming decision (resolved, not defaulted):** the routes are **`GET /api/interviews`** and
**`GET /api/interviews/{id}`**, NOT the `/api/sessions` this section originally named. That wording
predates Phase A's *session → interview* rename; "one word for one thing" wins, so the whole wire
contract stays `interview`. Recorded here so it isn't re-litigated.

**Design fork (resolved): the list stays in FastAPI, not PostgREST.** Reasons as noted below —
one auth story, the scorecard needs shaping, and a History view speaking table names would
re-couple the SPA to the schema Phase A normalized. `list_interviews` scopes by the verified uid
in the WHERE clause (the ownership IS the query), so that route needs no separate `require_ownership`.

**Backend (done, committed):**
- **`server/tools/interview.py`** — `list_interviews(profile_id)` (owner-scoped, newest-first,
  reads each interview's `overall` via the new 1:1 relationship), `save_scorecard(interview_id,
  overall, answers)` (the three-level nested write — scorecard → entries → per-dimension scores —
  resolving each grader dimension NAME to `rubric_dimensions.id`, dropping unresolved names,
  idempotent via delete-then-insert), and `get_scorecard(interview_id)` (reads the persisted grade
  back into the live `Scorecard` shape; recomputes `dimension_averages`, keeps the cached `overall`).
- **`server/db/models.py`** — added `Interview.scorecard` (1:1, `uselist=False`, `viewonly=True`,
  selectin) so the list reads the grade in one load. **No column, no migration** — pure ORM.
- **`server/api.py`** — `GET /api/interviews` (list) and `GET /api/interviews/{id}` (transcript via
  `get_interview` + grade via `get_scorecard`, guard order exists→owns). `POST /api/scorecard` now
  **persists** via `save_scorecard` (500s if the store fails rather than pretending it saved).
- **THE AGGREGATE REFACTOR (`server/tools/scoring.py`, NEW).** `grading.aggregate` lived in the LLM
  module; reusing it from the data layer would drag `pydantic_agent` + the model into `tools/` just
  to average numbers. Moved the arithmetic DOWN into a pure leaf module both call: `aggregate_scores(
  pairs, dimensions=None)` takes a flat `(name, score)` stream, so `grading.aggregate` is now a thin
  adapter (flatten `AnswerGrade`s, pass the dimension whitelist) and `get_scorecard` calls it with no
  whitelist (persisted rows are already clean). One implementation, no LLM stack in the data layer —
  the same `no-indirection` instinct as dropping the MCP round-trip in Phase A.

**Frontend (scaffolded):**
- **`client/src/ScorecardView.tsx` (NEW)** — extracted verbatim from `App.tsx` so the History detail
  view reuses the SAME component; live and persisted grades share the `Scorecard` shape (the
  persisted one just leaves per-dimension `note` empty — the schema stores only the score).
- **`client/src/api.ts`** — `getMyInterviews` (query) + `getInterviewDetail` (query) + the
  `InterviewSummary` / `InterviewDetail` types. Queries, not mutations: cacheable GETs.
- **`client/src/HistoryPage.tsx` (NEW)** — LIST (role/level/date/overall, em-dash for ungraded,
  click → detail via local `selectedId`) AND the `InterviewDetailView` drill-in (transcript +
  `{data.scorecard && <ScorecardView card={data.scorecard} />}`) are both implemented.
- **`client/src/main.tsx`** — `/history` route inside the `<ProtectedRoute>` block; a "View past
  interviews" `<Link>` in `App.tsx`.
- Drive-by: fixed the committed sign-out code's `session.user.email` (nullable per `useAuth`) to
  `session?.user.email` so `tsc` passes.

**Follow-up transcript — the OPEN-TURN model (new schema work, needs a migration applied).**
The transcript first pulled each turn's question text from the scorecard, so an UNGRADED interview
showed no questions. Fixed in two steps:
1. **Question text on the turn** (no scorecard dependency): `get_interview` now returns
   `question_text = turn.prompt_text or turn.question.text`, and `InterviewTurn` gained the field.
2. **The real fix — a turn is now an EXCHANGE, born at ask-time.** A follow-up answer records under
   its parent `question_id` (grouping unchanged), but the transcript showed the *parent bank
   question* for a probe, which read confusingly. Rather than parse the probe out of
   `message_history` (pydantic-ai JSON), a turn now stores the exact prompt and is created when the
   question/probe is PRESENTED, completed when the answer arrives:
   - **`turns.prompt_text`** (the exact question/probe shown) + **`turns.answer` is now NULLABLE**
     (`NULL` = presented-but-unanswered = the "open" turn; `""` is a real blank answer and closes it).
   - **Partial unique index `uq_one_open_turn_per_interview`** (`WHERE answer IS NULL`) makes "at
     most one open turn per interview" a DB guarantee — so `record_answer` finds the turn to
     complete with `WHERE interview_id=? AND answer IS NULL`, **no turn id threaded through the
     client** (it still holds only `interview_id`).
   - **`open_turn(interview_id, question_id, prompt_text)`** (NEW, backend-only, NOT an MCP tool):
     called at `POST /api/interview` (first question) and in the follow-up/advance branches of
     `/api/answer`. The advance `open_turn` is **inside** the `next_question == ok` block, so an
     exhausted bank falls to the END branch and opens nothing — a finished interview has ZERO open
     turns. **Complete-then-open** ordering everywhere keeps the index happy.
   - **`record_answer(interview_id, question_id, answer)`** now COMPLETES the open turn (UPDATE, not
     INSERT). `question_id` was kept (not strictly needed to find the turn) as a GUARD: the open
     turn must be for that question, else refuse. MCP tool signature therefore unchanged.
   - `/api/answer` gained an **empty-answer 400 guard** (before the LLM call); `/api/scorecard`
     **skips `answer IS NULL`** turns; migration **`f3b9c1d5a7e2`** adds the column, makes `answer`
     nullable, backfills `prompt_text` from `question.text`, seeds one open turn per in-progress
     interview, and creates the index. `message_history` stays — `turns` is the human transcript,
     `message_history` is the model's replay buffer (reactions + clarifications + library shape).

**Closed:**
1. **Migration applied** (`f3b9c1d5a7e2`, DB at head).
2. **Verified live:** the transcript shows the ACTUAL follow-up probes (not the repeated bank
   question).
3. Still deferred (own follow-up): `save_interview_summary` is implemented + registered but nothing
   calls it — a one-line wrap-up on `/api/scorecard` if History wants a summary blurb.

### Phase D — ✅ COMPLETE (seniority-aware questions + a paginated role/level picker)

*Branch `questions-by-level`. Backend level-filtering verified via `python -m tools.questions`
smoke test; the paginated option endpoints verified returning the `Page` envelope; client
`npx tsc --noEmit` clean.*

**The idea:** interview questions and interviewing are now LEVEL-AWARE (entry/mid/senior), with
**at-or-below-by-rank** semantics — a senior interview draws entry + mid + senior questions, a mid
interview entry + mid, an entry interview only entry. `levels.rank` is the column that makes "at or
below" orderable; a plain string level couldn't express it. The 5 seed questions were assigned
starter levels (be-1 entry, be-2 senior, be-3 mid, pm-1 entry, pm-2 mid); the bank author adds more.

**Backend — level filtering.**
- **`server/tools/questions.py`** — `next_question(role, level=None, asked_ids=None)`. `level` is
  OPTIONAL (defaults None = no filter = pre-Phase-D behaviour, so the MCP tool, `mcp_client_demo.py`,
  and the smoke test keep working). When a level is passed, it resolves the `levels` row, guards an
  unknown slug (`not_found` envelope), and filters `Question.level_id.in_(select(Level.id).where(
  Level.rank <= level_row.rank))`. A question with `level_id` NULL has no rank and is EXCLUDED — an
  unleveled question isn't in any level's set until assigned one.
- **`server/mcp_server.py`** — the `next_question` MCP wrapper gained the `level` param, delegating on.
- **`server/tools/interview.py`** — `load_interview_state` returns `level` (the slug), so `/api/answer`'s
  advance branch can filter `next_question` by the interview's level, not just its role.
- **`server/api.py`** — `POST /api/interview` threads `req.seniority` into the first `next_question`;
  the advance branch threads `state["level"]`.
- **`server/db/seed.py`** — resolves each question's `level` slug → `level_id`, raises on an unknown
  level, backfills existing rows. **`server/data/questions.json`** — each question gained a `level`.

**Backend — the picker's option endpoints (server-side pagination).**
- **New dep `fastapi-pagination`** (`>=0.15,<0.16`). Provides `Params` (page/size query params),
  the `Page[T]` response envelope, and `apaginate(session, stmt, params)` (the ASYNC ext entry point
  — `paginate` is deprecated for AsyncSession in 0.15.16, removed in 0.16) that runs the COUNT +
  LIMIT/OFFSET. The FastAPI/async-SQLAlchemy analog of the Node paginate plugins.
- **`list_roles(params, search=None)` / `list_levels(params, search=None)`** build the statement
  (our ordering + optional `ilike` search on name) and hand it to `apaginate`. **Division of labour:**
  the SEARCH is ours (a domain decision), the PAGING/COUNT is the library's — no hand-written
  `.limit()/.offset()`. Only scalar columns are read downstream, so serialization after the session
  closes is detached-safe.
- **`server/api.py`** — `RoleOut {slug,name}` / `LevelOut {slug,name,rank}` Pydantic models
  (`model_config = from_attributes` coerces the ORM rows); `GET /api/roles` → `Page[RoleOut]` and
  `GET /api/levels` → `Page[LevelOut]`, each taking `params: Params = Depends()` + our `q` +
  `require_user`. **`add_pagination(app)` is deliberately NOT called** — it breaks on import against
  FastAPI 0.139 (`get_body_field() unexpected kwarg 'body_params'`), and it isn't needed: `Params` is
  passed explicitly to `apaginate` and declared explicitly as a route dependency. A NOTE in api.py
  records this so it isn't "helpfully" re-added.

**Frontend — a reusable async, paginated select + a separate RHF wrapper.**
- **New deps** `react-select` + `react-select-async-paginate` (both installed explicitly; npm 6
  doesn't pull peer deps, same gotcha as react-router).
- **`client/src/components/AsyncPaginateSelect.tsx` (NEW)** — a reusable, RHF-AGNOSTIC select that
  owns the WHOLE pagination dance internally (cursor threading, row→Option mapping, `hasMore`). A
  caller differentiates one instance from another by injecting the ENDPOINT — a lazy RTK Query
  trigger passed as `fetchPage` — and nothing else. Speaks react-select's native `{value,label}`
  Option shape so the chosen option carries its own label (async loading can't guarantee it's in the
  currently-loaded page to look up). *(Design note: the loadOptions closure was first written at the
  call site, then moved INSIDE the component at the user's direction — the caller injects the endpoint
  trigger, the component builds loadOptions from it. Centralizes fetch/paginate/map in one place.)*
- **`client/src/components/ControlledAsyncPaginateSelect.tsx` (NEW)** — the React Hook Form
  integration, kept SEPARATE (the separation-of-concerns the user asked for). Generic over the form
  (`<TForm extends FieldValues>`), wraps the select in a `<Controller>` that supplies
  value/onChange/onBlur; forwards `fetchPage` + the rest through. The one type assertion at the
  boundary: the field value is asserted `SelectOption | null` (the wrapper's contract is that `name`
  points at such a field).
- **`client/src/api.ts`** — `getRoles`/`getLevels` are now `builder.query<Page<T>, {q?,page?}>` hitting
  `/roles?q=&page=` / `/levels?q=&page=`; a generic `Page<T>` type + `RolePageItem`/`LevelPageItem`
  mirror the backend envelope. The **LAZY** hooks (`useLazyGetRolesQuery`/`useLazyGetLevelsQuery`) are
  exported — the select calls the trigger imperatively inside its loadOptions, not on mount.
- **`client/src/App.tsx`** — the useState picker (+ two defaulting effects + raw `<select>`s) is
  REPLACED by a React Hook Form `<form>` over `StartFormValues = {role, level: SelectOption | null}`,
  `mode: "onChange"`. Two `ControlledAsyncPaginateSelect`s (role + level), each handed its lazy
  trigger as `fetchPage`, `rules={{ required: true }}`. Submit unwraps each Option's `.value` (slug)
  and sends `startInterview({role, seniority})`. No auto-default to the first option — an explicit
  required pick is cleaner with async-loaded options; Start is disabled until `formState.isValid`.

**Deferred / not gaps:** only the 5 seed questions carry levels so far (the bank author adds more);
the picker's pagination is exercised more than 2 roles / 3 levels need — the point was the reusable
paginated pattern for larger future lists (a growing question bank, tags).

### Phase E — ✅ COMPLETE (grounded + level-aware grading, verified via the grader smoke test)

*Grader given its own separate model; the authored reference brief + the interview's level now
flow into grading. All server modules compile; `mcp_server.py --list` shows the new surface;
`python grading.py` produced a grounded, level-calibrated grade.*

**The idea:** grading is now GROUNDED in an authored per-question **reference brief** (leveling
bands + tiered bad/good/great concept anchors, phrased as *demonstrated capability* not keywords)
and CALIBRATED to the interview's **level** (the same answer clears entry but not senior). The
brief is a deterministic `question_id → brief` join — a `reference://{question_id}` MCP
**resource**, NOT RAG. An un-briefed question still grades, just ungrounded (fallback to priors).

**Grading source — authored markdown briefs.**
- **`server/data/reference_briefs/<slug>.md`** — one markdown file per question; the FILENAME is
  the question slug. Chosen over inline JSON because briefs are long-form prose that reads/edits
  far better as markdown. `be-2` (rate limiter) authored as the worked exemplar; the rest are the
  bank author's to write (be-1/be-3/pm-1/pm-2 currently un-briefed → graceful `not_found`).
- **`server/db/seed.py`** — scans `reference_briefs/*.md` and upserts `reference_briefs` rows. The
  ONE place the seeder UPDATES in place (besides the Phase D level backfill): briefs get tuned
  iteratively, so re-seeding after an edit picks up new text (create if missing, overwrite if
  changed). An unknown slug is a loud error (mirrors the level check). `created["briefs"]` tracks it.

**Backend — the read helper + MCP surface.**
- **`server/tools/questions.py`** — `get_reference(question_id)`: resolve slug → `Question`, then
  query `ReferenceBrief` DIRECTLY by `question.id` (design choice: keeps the hot question-fetch
  paths — `next_question`, the transcript — from dragging brief text they never use; no relationship
  added to the `Question` model). Returns `{status:"ok", question_id, brief}` or a graceful
  `not_found` for BOTH an unknown question and an un-briefed one.
- **`server/mcp_server.py`** — `reference://{question_id}` **resource** (thin wrapper → `get_reference`,
  mirrors `question://`). For EXTERNAL clients; the backend grader imports `get_reference` directly
  (the Phase A "no transport to ourselves" rule). RLS already makes `reference_briefs` deny-all over
  PostgREST (the answer key), so no anon-key read path exists.

**Grader — its own model + brief/level threading.**
- **`server/grading.py`** — `grader_agent` now runs on a SEPARATE `grader_model`
  (`GoogleModel`, currently hardcoded to `gemini-3.5-flash-lite`), distinct from the interviewer's
  `gemini-3.1-flash-lite-preview`; grading runs once per interview, so the grader's model is chosen
  independently. `grade_one(question_id, question_text, answer, rubric_text, level=None)` FETCHES the
  brief itself (`get_reference`, tolerating `not_found` → `""`) and threads `reference_brief` + `level`
  into `evaluate_answer`. The smoke test passes real slugs (`be-2`/`be-1`) so it exercises the fetch.
- **`server/prompts.py`** — `evaluate_answer` gained optional `reference_brief` + `level` (defaults
  keep the MCP wrapper + pre-Phase-E callers working). The instruction prose now (a) grounds scoring
  in the brief's bad/good/great anchors, (b) calibrates to the level, (c) rewards demonstrated
  understanding over keyword presence, and falls back to plain rubric grading when brief/level absent.
  The optional brief/level sections render nothing-dangling when empty.
- **`server/mcp_server.py`** — the `evaluate_answer` prompt wrapper mirrors the new optional signature.

**API — level flows to the grader.**
- **`server/tools/interview.py`** — `get_interview` now returns `"level"` (the `levels.slug`),
  which is what `/api/scorecard` reads to grade at the right bar.
- **`server/api.py`** — `/api/scorecard` reads `level` off the interview and passes `question_id` +
  `level` into `grade_one`.

**Verified live:** `mcp_server.py --list` shows `reference://{question_id}` and the extended
`evaluate_answer` args; `python -m db.seed` loads the be-2 brief idempotently; `python -m tools.questions`
returns the be-2 brief and `not_found` for un-briefed be-1; `python grading.py` produced a grade that
CITES the brief's own concepts (fail-open/closed, X-RateLimit-*, edge-vs-app) and calibrated to level
("for a senior" vs "for an entry level candidate") — the plan's Phase E acceptance check.

**Config note:** `GRADER_MODEL` is currently HARDCODED in `grading.py` rather than read from
`.env`; the scaffold's `os.environ.get("GRADER_MODEL", USE_MODEL)` form is the config-in-env option
if the model id should later change without a code edit.

**Deferred / not gaps:** only `be-2` has a brief so far (the rest fall back to ungrounded grading
until authored); pgvector/RAG-backed retrieval stays deferred to when briefs get long or the bank
outgrows hand-authoring; the full HTTP round-trip of `/api/scorecard` reading `level` off a real
interview wasn't curl-tested (the grader core is proven via the smoke test, and the wiring compiles).

### Phase F — ✅ COMPLETE (engine-switchable neural TTS, latency-masked, verified live in the SPA)

*Branch `neural-tts`. Client `npx tsc --noEmit` clean; `python -m py_compile api.py` clean. Tested end
to end in the browser: the OpenAI voice plays with no `App.tsx` change to the call sites, the free
browser voice is selectable, and text now reveals in sync with the audio.*

**Design fork (resolved, NOT the plan's default):** the OUTPUT adapter routes through **RTK Query via
a `useSpeak()` hook**, not a raw `fetch` in a module function. The plan said "swap speak()'s body",
but a raw fetch would DUPLICATE api.ts's `prepareHeaders` auth. So `speak()` became a hook wrapping
`useTtsMutation` (auth + origin come free); App call sites are unchanged. Recorded as the
`route-client-http-through-rtk-hook` memory. RTK Query hooks only run during render, hence the shape.

**Backend — `server/api.py`.** `POST /api/tts`: `TtsRequest {text}`, `Depends(require_user)` **wallet
gate** (an open TTS proxy is a stranger's OpenAI bill — same reasoning as `/api/transcribe`), reuses
the lazy `get_openai_client()`, returns `fastapi.Response(content=audio_bytes, media_type="audio/mpeg")`
(binary, not a dict). Guards: empty text → 400, `len(text) > 4096` → 413 (OpenAI's own input cap — a
**character** ceiling, NOT transcribe's byte/MB math, which was a category error when copied over).
Model is **`tts-1`** (OpenAI's latency-optimized voice; switched from `gpt-4o-mini-tts` after testing
showed a 1–2s gap), `voice="alloy"`, `response_format="mp3"`, read async via `await resp.aread()`.

**Client — `client/src/api.ts`.** `tts` mutation returns a **`Blob`** via `responseHandler: r =>
r.blob()` (the one binary-response endpoint — fetchBaseQuery's default `r.json()` would choke on mp3);
`TtsRequest` type; `useTtsMutation` exported.

**Client — `client/src/voice/speech.ts`.** `speak()` → **`useSpeak(engine)`** hook, returning
`{ speak(text, onReady?), speaking }`:
- **Two engines behind ONE `speak(text, onReady)` contract** (App stays engine-blind — the thesis):
  `speakOpenAI` (neural `/api/tts`, spends tokens) and `speakBrowser` (the RESTORED `SpeechSynthesis`
  path — free/robotic, for debugging without burning credit). The old `voicePrefs`/`useVoices`/
  `pickPreferredVoice` block I'd flagged "dead-once-verified" came **back to life** as the browser
  engine's voice machinery rather than being deleted. `useSpeak(engine)` dispatches.
- **Leak-free audio cleanup (Option A):** `currentRef` pairs the `HTMLAudioElement` WITH its object
  URL, so every path revokes exactly once — natural end (`onended`), barge-in (pause + revoke the
  replaced clip, since `pause()` never fires `ended`), `play()` rejection (autoplay blocked), and a
  synth failure that returns early WITHOUT disturbing a clip still playing.
- **`onReady` callback** fires the instant audio actually starts (and on every failure path), letting
  the caller sync text to sound.

**Client — `client/src/App.tsx`.**
- `const { speak } = useSpeak(ttsEngine)`; call sites (`speak(res.message, …)`) otherwise unchanged.
- **Latency masking (#5), done RIGHT:** instead of showing text 1–2s before sound, a new interviewer
  turn pushes a `pending` bubble rendering **"thinking…"**, and `speak(text, () => revealLine(id, text))`
  swaps in the real text the moment audio starts — **text + voice land together.** `Line` gained
  `id` (a `useRef` counter — stable key, race-safe reveal by id) + `pending`. The earlier standalone
  "🔊 speaking…" indicator was removed in favor of this.
- **Engine picker:** a **`react-select`** dropdown (same widget family as the kickoff role/level
  selects; a plain static options list, not the async-paginate variant — recorded as the
  `prefer-react-select-for-dropdowns` memory) toggles `ttsEngine` (`"openai"` default | `"browser"`).
  Works mid-interview — `useSpeak(engine)` just re-dispatches the next `speak()`.

**Deferred / not gaps:** the **mode-flag gate** (`speak()` + mic behind a per-session voice vs
text-only flag — the dual-mode split; when built, text-only mode should skip the thinking→reveal wait);
persisting the engine choice across reloads (a `localStorage` mirror); cross-engine mid-utterance stop
(switching engines while a clip plays can briefly overlap — harmless for a debug toggle). The
SpeechSynthesis block is NO LONGER slated for removal — it's the free engine now.

**Next up — Phase G (production hardening & deploy):** env-driven CORS, `client/vercel.json` SPA
rewrite + `VITE_*` vars in Vercel, a FastAPI `Dockerfile` for Render/Railway, keep the guardrails.

### Resume an in-progress interview — ✅ IMPLEMENTED (branch `resume-session`)

*Feature (not a numbered phase). Backend `python -m py_compile` + app-import/route-registration
clean; client `npx tsc --noEmit` clean. Live end-to-end (resume a real unfinished interview in the
SPA) still to run via the run-interview-helper skill.*

**The idea:** a signed-in user can reopen the interview they left unfinished and keep answering from
the exact question on the table. It leans entirely on the durable state Phase A already gave us — no
new mutation. **The OPEN TURN is the resume point**: a non-finished interview always has exactly one
turn with `answer IS NULL` (the `uq_one_open_turn_per_interview` index), and its `prompt_text` is the
last question asked. Completed turns are the transcript to redraw; the next `POST /api/answer`
continues from the persisted `message_history` + that same open turn. Follow-up PROBES are preserved
(they're turns); only clarification back-and-forth is absent from `turns` (it lives in
`message_history`, which the model still replays) — matching the History detail view.

**Product rule:** only the **most recent unfinished** interview is resumable (ordered by
`updated_at desc`), enforced SERVER-SIDE so bypassing the client can't reopen a stale one. Starting a
new interview naturally demotes the old one out of resumability. "Ignore" on the banner is a soft,
persisted client dismissal (localStorage) — it does NOT abandon the interview, and a newer unfinished
one still surfaces. No schema change, no abandon flag.

**Backend (`server/`):**
- `tools/interview.py` — `get_resumable_interview(profile_id)` (single indexed `LIMIT 1`,
  `updated_at desc`; returns the SAME card shape as `list_interviews` so the response type doesn't
  fork, or None) and `load_resume_payload(interview_id)` (walks turns once → completed `turns` +
  the open turn's `current_question`; role/level as names; stringified `profile_id`).
- `api.py` — **`GET /api/interviews?resumable=true`** reuses the existing list route (a `resumable:
  bool` query param), returning the one resumable interview as a 0-or-1-element list. **`GET
  /api/interviews/{id}/resume`** hydrates: guard order exists(404)→owns(403)→not done(409)→IS the
  resumable one (409, via `get_resumable_interview`). Route declared with a distinct trailing segment
  so it doesn't collide with the detail route; the `resumable` flag needed no new route.

**Frontend (`client/src/`):**
- `api.ts` — `tagTypes: ["Interviews"]`; `getMyInterviews` takes a **generic `QueryParams` bag**
  (via fetchBaseQuery `params`) and provides the tag; `startInterview`/`submitAnswer`/`getScorecard`
  invalidate it so the banner recomputes. New `getResume` query + `useLazyGetResumeQuery`. `TurnBase`
  extracted; `InterviewTurn` (answer nullable) and `ResumeTurn` (answer string) extend it.
- `components/ResumeBanner.tsx` (new, shared) — asks `getMyInterviews({ resumable: true })`, reads
  `interviews[0]`, renders the "Unfinished session" banner with **Resume** (nav to `/session` with
  `{ interviewId, role, level, resume: true }`) and **Ignore** (localStorage dismissal). Dropped on
  both `DashboardPage` (replacing the static mock banner) and `InterviewsPage`.
- `SessionLayout.tsx` — `SessionNavState.firstMessage` now optional + `resume?: boolean`. **Refresh
  guard:** it SNAPSHOTS the nav into `useState` on mount, then STRIPS it from the history entry
  (`navigate(pathname, {replace, state: null})`). React Router keeps `location.state` in
  `window.history.state`, which survives a hard refresh — so without this, a mid-interview refresh
  re-seeded SessionPage from stale nav (re-asking answered questions, desyncing the open turn). Now
  the live session runs off the snapshot while a refresh reloads a state-less entry → the existing
  `!interviewId` guard bounces home → the banner reattaches to server truth. Same path replace keeps
  SessionPage mounted (no lost transcript).
- `SessionPage.tsx` — the seed effect branches: **resume** triggers `getResume`, rebuilds the
  transcript from completed turns, appends `current_question` as the current interviewer line, and
  speaks it (409/403/404 → redirect home); **fresh** is the unchanged firstMessage seed.
- `helpers.ts` / `constants.ts` — `load/addIgnoredInterviewId` + `IGNORED_INTERVIEWS_STORAGE_KEY`.

**Deferred / not gaps:** InterviewsPage's row list stays static mock — only the banner was added
there (the resumable-row highlight would need the table wired to real data, a separate effort). A
`/session` hard-refresh intentionally bounces home (see the SessionLayout refresh guard) rather than
self-recovering in place — the banner offers a clean resume; no deep-link `/session/:id` recovery yet.

### Profile pictures — ✅ IMPLEMENTED (branch `profile-picture-upload`)

*Feature (not a numbered phase). Backend `py_compile` + app-import/route-registration clean; alembic
chain single-headed at `b7e3f1c9a204`; client `npx tsc --noEmit` clean. Live end-to-end (a real
upload against Supabase Storage) still to run — it needs the storage bucket/policy script applied and
the avatar column migrated first (see below).*

**The idea:** a user can upload a profile picture on a new **`/settings`** page (reached from the
account avatar in the nav), and it then shows **everywhere the initials otherwise show** — the nav, the
session participant cell, and the "You" transcript rows. No picture → initials, unchanged.

**Storage decision (resolved): client-direct Supabase Storage.** The image bytes go straight from the
SPA to a public `avatars` bucket via supabase-js (the same client used for auth) — NOT proxied through
FastAPI, NOT stored as bytea. This is the one place the SPA talks to Supabase for something other than
auth, and a considered exception to "all data through FastAPI": a profile picture isn't interview data,
it's a public image, and Storage is the door built for it. The backend still owns the POINTER and
validates it.

**Backend (`server/`):**
- `db/models.py` — `Profile.avatar_url` (nullable `String(512)`): the public object URL, or NULL = no
  picture. The bytes live in Storage; this column is just the pointer the SPA renders in an `<img>`.
- `db/migrations/versions/b7e3f1c9a204_profile_avatar_url.py` — adds the column (down_revision
  `d4a2c6e8b135`). Column only — the storage side is deliberately NOT in the Alembic chain.
- **`db/policies/storage_avatars_bucket.sql` (NEW folder `db/policies/`)** — the `avatars` bucket +
  a `FOR ALL` `storage.objects` policy confining a user to their own `<uid>/` folder (the
  `(storage.foldername(name))[1] = auth.uid()` pattern). **Must be `FOR ALL`, not write-only** — even
  a public bucket's upload needs the `authenticated` role to SELECT the row it writes (storage-api's
  `INSERT ... RETURNING` / upsert), so write-only policies fail the upload with a misleading "new row
  violates RLS." **Run once in the Supabase SQL editor**,
  not via Alembic: it's DDL against the `storage` schema (owned by `supabase_storage_admin`), which the
  pooler's `postgres` role may lack privilege for — a failure mid-migration would roll back the column
  too. Idempotent. Kept in a `policies/` folder, not `migrations/`, because it's out-of-band one-time
  setup, not a versioned schema change.
- `tools/interview.py` — `get_profile` now returns `avatar_url`; **`set_profile_avatar(profile_id,
  avatar_url)`** (NEW) sets OR clears it. Split out from `set_profile_defaults` on purpose: role/level
  use None = "leave alone", but clearing the avatar IS setting None, so the meanings would collide — a
  dedicated helper has no "leave alone" case and stays sentinel-free.
- `api.py` — the avatar is a **singleton sub-resource** with its own verbs: **`PUT /api/profile/avatar`**
  (set/replace — idempotent, covers first upload and replacement) and **`DELETE /api/profile/avatar`**
  (remove). `PATCH /api/profile` is untouched (role/level only). PUT **validates** the URL against
  `AVATAR_URL_PREFIX = <SUPABASE_URL>/storage/v1/object/public/avatars/` (+ ≤512 chars): a PUT body is
  a string a hostile client could set to anything, and it's later rendered in an `<img src>`, so
  pinning the prefix means a user can only point their avatar at a file they were allowed to upload.

**Frontend (`client/src/`):**
- **The identity lives in a Redux slice, not props** (`userSlice.ts` — `{ initials, avatarUrl }`). One
  writer, **`components/IdentitySync.tsx`**, mounted in `ProtectedRoute`'s authenticated branch, mirrors
  initials (from the Supabase session) + `avatar_url` (from `useGetProfileQuery`) into the slice; every
  avatar reads it with a selector. `store.ts` gains the `user` reducer + typed `useAppDispatch`/
  `useAppSelector`. This replaced an earlier prop-drilling pass (avatarUrl threaded through
  VoiceColumn/ParticipantCell/TextColumn/MessageRow) — the slice is why none of that plumbing exists.
- `components/Avatar.tsx` (NEW, dumb) — picture-or-initials box; sizing/framing per call site.
  `components/UserAvatar.tsx` (NEW, store-connected) — self-supplies from the slice; call sites render
  `<UserAvatar className=… textClassName=… />` and thread nothing. `MessageRow` ("You" rows),
  `SessionPage` `ParticipantCell`, and `AppNav` (linking to `/settings`) all use it; the hardcoded
  `"JY"` in MessageRow is gone.
- `pages/SettingsPage.tsx` (NEW) + `/settings` route (in `ProtectedRoute`). Pick → `validateAvatarFile`
  → `supabase.storage.upload(<uid>/avatar, { upsert, contentType })` → `getPublicUrl` (+ `?v=` cache
  bust) → `useSetAvatarMutation` (PUT). Remove → `useDeleteAvatarMutation` (DELETE the pointer first,
  then best-effort delete the object). **One flow flag** (`busy`) spans the whole pipeline. The Profile
  tag invalidates → IdentitySync re-syncs → every avatar updates with no manual refetch.
- `api.ts` — `ProfileData.avatar_url`; `useSetAvatarMutation` (PUT) + `useDeleteAvatarMutation`
  (DELETE), both invalidating `Profile`. `helpers.ts` — `avatarObjectPath` + `validateAvatarFile`
  (pure). `constants.ts` — `AVATAR_BUCKET` / `AVATAR_MAX_BYTES` / `AVATAR_ACCEPTED_TYPES`.

**To finish before it works live:** (1) apply migration `b7e3f1c9a204` (`alembic upgrade head`);
(2) run `db/policies/storage_avatars_bucket.sql` in the Supabase SQL editor. Both are one-time.

**Deferred / not gaps:** no server-side image resize/reencode (a 2 MB client cap + `contentType`
only); the `?v=` cache-bust reuses one fixed object path rather than unique filenames (so no orphan
cleanup needed).

### Settings page — full account settings — ✅ (branch `settings-page`, 2026-09-17)

SettingsPage went from picture-only to a full account page. It's now a thin **shell** (`pages/
SettingsPage.tsx`) stacking three self-contained cards under `components/settings/`, each owning its own
form/data/save with **one busy flag** apiece; nothing is threaded between them.

- `SettingsCard.tsx` — the shared card chrome + heading (+ optional description); dumb, takes children.
- `AvatarCard.tsx` — the pre-existing avatar upload logic, lifted verbatim into its own card (behaviour
  unchanged: client-direct Storage upload → PUT `/api/profile/avatar`; the `saving` flow flag).
- `AccountCard.tsx` — name + email + password in **ONE form**, all landing in a **single
  `supabase.auth.updateUser({ data, email, password })`** call (Supabase auth, client-direct; NO
  FastAPI hop — these are auth-user attributes). Name/email pre-filled via `deriveName`/current email
  (ref-guarded seed); password fields start blank. On Save:
  - **Name (option A, always sent, idempotent):** `data.first_name` + `data.last_name` **and** the
    combined `display_name` kept in sync (`displayNameFrom`), so the Supabase dashboard column and the
    app's initials (`initialsFrom`) + dashboard greeting keep working. USER_UPDATED → AuthProvider
    mirror → IdentitySync → nav initials refresh, no manual refetch.
  - **Email:** included ONLY when it changed (else the confirmation email would re-fire). Does NOT
    change immediately — shows a "confirmation link sent" note, never touches `session.user.email`.
  - **Password: OPTIONAL** — blank = untouched, and the whole group is skipped. When a new password is
    typed, the CURRENT password becomes required and is **verified by re-running `signInWithPassword`**
    first (a wrong one errors "Current password is incorrect" and nothing changes; a correct one just
    refreshes the session in place), then the new password rides along in the same updateUser. Shared
    `StrengthMeter` (shown only once typing starts). One `isSubmitting` flag spans verify + update.
    *(This replaced an earlier split into NameCard/EmailCard/PasswordCard — combined per user request.)*
- `DefaultsCard.tsx` — **our backend**: the dashboard's role/level pickers as a standalone save-default
  form (`useUpdateProfileMutation` → PATCH `/api/profile`); same default the dashboard's "Set as
  default" writes, pre-filled from `useGetProfileQuery` (ref-guarded seed).
- **SignupPage** now collects **First + Last name** (both required) too, storing the same three keys.
- Shared pure helpers in `helpers.ts`: `passwordStrength` (also **deduped** out of SignupPage +
  ResetPasswordPage), `deriveName`, `displayNameFrom`. `tsc && vite build` clean.

**No backend/DB change** — names live in `user_metadata`; `profiles.display_name` (set by the signup
trigger, unread by the client) is intentionally left as-is. **Deferred:** email change relies on
Supabase's default confirmation email templates/redirect being configured for the deployed domain.

### Question bank + roles expansion (system design) — ✅ (branch `increasing-question-bank-and-frontend-changes`, 2026-09-17)

Grew the bank from 5 questions / 2 roles to **20 questions / 4 roles**, all data-driven (no client
change — roles come from `GET /api/roles`, questions from the same tools).

- **Two new roles in `questions.json`:** `fullstack-engineer` (rubric: Requirements & scoping /
  Technical depth / Tradeoff reasoning / Communication & structure) and `frontend-engineer` (rubric:
  Clarity / Technical depth / Tradeoff reasoning / UX & accessibility awareness).
- **15 `system-design` questions** adapted from ALL 16 FREE HelloInterview problem breakdowns
  (`/learn/system-design/in-a-hurry/problem-breakdowns`), reworded like the existing `be-2` rate
  limiter. The 16th free problem, the rate limiter itself, was ALREADY in the bank as `be-2` — so
  instead of duplicating it we attached `be-2` to `fullstack-engineer` too. New slugs: `sd-bitly`
  (entry); `sd-ticketmaster`, `sd-fb-news-feed`, `sd-whatsapp`, `sd-youtube`, `sd-dropbox`,
  `sd-gopuff`, `sd-tinder`, `sd-leetcode`, `sd-fb-live-comments`, `sd-web-crawler`, `sd-fb-post-search`
  (mid); `sd-top-k`, `sd-uber`, `sd-ad-click-aggregator` (senior — the genuinely harder,
  data-intensive/consistency-heavy ones). Levels follow "mostly mid, simplest = entry, hardest =
  senior"; the at-or-below filter means an entry interview draws only `sd-bitly`, a mid interview
  draws the entry+mid set, a senior interview draws everything.
- **N:N mapping:** each SD question is authored under BOTH `backend-engineer` and `fullstack-engineer`
  in the JSON, so the seed reuses the question row by slug and adds a second `question_roles` pairing.
  Final counts: backend-engineer = 18 questions (3 original + 15 SD), fullstack-engineer = 16 (15 SD +
  the shared `be-2`). Frontend candidates getting non-frontend SD questions was the thing we AVOIDED —
  `frontend-engineer` is intentionally created EMPTY.
- **15 reference briefs** (`data/reference_briefs/sd-*.md`, ~4.3–4.9k chars each), each in the `be-2`
  house style — capability-phrased anchors, a bad/good/great gradation, and per-level bars — with each
  article's bad/good/great solutions adapted (in our own words, not copied) into the leveling: entry
  lenient on "bad" answers, senior must reach "great" and drive the tradeoffs.
- **Seeded + verified in two passes:** first batch `roles=2, questions=5, question_roles=10, briefs=5,
  dimensions=8, tags=4`; second batch `questions=10, question_roles=21 (10 SD × 2 roles + be-2→
  fullstack), briefs=10, tags=6`. Read-path smoke tests confirmed both rubrics, `next_question` per
  level, the empty frontend role, and every brief loading.

All 16 free HelloInterview problems are now represented; further SD growth would be the PREMIUM/locked
HelloInterview problems (not accessible). `frontend-engineer` was seeded EMPTY in this pass and is
populated in the next section.

### Frontend questions + shared AI-collaboration questions — ✅ (branch `increasing-question-bank-and-frontend-changes`, 2026-09-17)

Populated the previously-empty `frontend-engineer` role with 15 questions, and shared the 4
AI-workflow ones onto backend + full-stack too (per user request). Bank is now
**35 questions across 4 roles** (backend-engineer=22, fullstack-engineer=20, frontend-engineer=15,
product-manager=2; counts overlap because SD + AI questions are N:N).

- **Source:** the Medium article "Top 15 Frontend Interview Questions for 2026" (Priyansh). 
  Each question ships with an answer, and the
  article's own "the definition gets a passing grade, the tradeoff gets the offer" framing maps
  directly onto our good-vs-great gradation.
- **11 frontend-only questions** (`fe-*`): `fe-hover-scale`, `fe-design-system`, `fe-box-model`,
  `fe-css-specificity`, `fe-responsive-design`, `fe-event-loop`, `fe-debug-react`, `fe-object-vs-map`,
  `fe-weakmap-gc`, `fe-scale-frontend`, `fe-llm-chatbot-protocol`. Levels: `fe-box-model` +
  `fe-object-vs-map` = entry (fundamentals, so an entry frontend interview isn't empty);
  `fe-design-system` + `fe-weakmap-gc` + `fe-scale-frontend` = senior; rest mid.
- **4 shared AI-collaboration questions** (`ai-*`, type mostly `behavioral`, level mid): `ai-workflow`,
  `ai-code-quality`, `ai-testing`, `ai-token-spend`. Authored under frontend + backend + fullstack in
  the JSON → N:N (`question_roles=23` on seed = 11 frontend-only + 4 AI × 3 roles). These are
  role-agnostic judgment questions. NOTE: Q1 (hover/rendering) stayed frontend-only — it's a CSS
  rendering question, not an AI-workflow one, despite sitting in the article's "AI" section.
- **15 reference briefs** (`data/reference_briefs/{fe,ai}-*.md`) in the `be-2` house style. New
  `question_types`: none (reused behavioral/technical/system-design). New tag `ai-collaboration`
  groups the AI questions.
- **Seeded + verified:** `python -m db.seed` → `questions=15, question_roles=23, briefs=15, tags=14`.
  Smoke test confirmed frontend has all 15, the AI questions on all three roles, `next_question`
  entry→`fe-box-model`, and every brief loading.

**RESOLVED:** the earlier "`frontend-engineer` is empty / interview immediately exhausted" gap is
gone — the role now has entry/mid/senior questions. Remaining bank growth = premium HelloInterview
problems (not accessible) or more frontend depth if desired.

### Bounded interviews: saved "My questions" + a frozen plan — ✅ (branch `allow-users-to-pick-questions-or-choose-random`, 2026-09-18)

The bank got large enough that "ask every question at or below the level" ran forever. Interviews now
ask a **frozen, finite plan**; candidates curate a saved set, with a sensible default when they don't.

- **Two new tables (`models.py` + migration `c7d9e1f3a5b2`, `down_revision=b7e3f1c9a204`, applied).**
  `profile_questions(profile_id, question_id)` — the durable saved "My questions" set, a plain N:N with
  **no role/level columns** (both derived by joining to the question). `interview_questions(interview_id,
  question_id, position)` — the plan frozen at kickoff (the join table the `asked_question_ids` docstring
  predicted). Both got owner RLS mirroring `interviews`/`turns`.
- **Plan builder (`tools/questions.py`).** `next_question`'s role+at-or-below-level filter extracted to
  `_filtered_questions_stmt`, reused by `build_interview_plan(db, role, level, profile_id) →
  (questions, from_saved)`: the saved set for that role+level if any, else `_default_plan` — up to
  `DEFAULT_PLAN_SIZE=3` of **increasing seniority** (one random per level band low→high, topped up from
  the pool, re-sorted). Also `list_questions_page` (paginated browse, computes a per-row `selected`
  flag; `mine=true` narrows to the saved set) and `save_saved_questions` (batch add/remove by slug).
- **`create_interview`** now flushes, materializes the plan (`InterviewQuestion` rows), and returns
  `first_qid`/`first_qtext`/`plan_size`/`from_saved`. **`load_interview_state`** exposes
  `next_planned_qid`/`next_planned_qtext` (first plan question by position not yet asked). **`/api/answer`
  advance** walks the plan instead of `next_question`; ends when it's spent. **`/api/interview`** takes no
  new wire fields (server reads the saved set) and returns `default_selection`/`plan_size`. New routes:
  `GET /api/questions` (Page[QuestionOut]), `PUT /api/profile/questions` ({add, remove} batch).
- **Frontend.** `api.ts`: `QuestionItem`, `getQuestions` + `saveQuestions` hooks, `Questions` tag.
  Reusable `QuestionsTable` (InterviewsTable design + checkbox column), `SelectionBar` (sticky
  stage→Save bar), and a `useQuestionSelection` hook (add/remove deltas that survive paging;
  `selectedCount = savedTotal + add − remove`; one batch Save + toast). Dashboard gained a **"My
  questions"** section (scoped to the picked role+level) + an **Add-question modal**; new **`/questions`**
  page (`AppNav` NavLink + protected route) scoped to the profile's default role. The Questions page is
  a **two-table split** — a "Saved" table over an "Other questions" table — sharing one selection + Save
  bar; on Save both refetch so a ticked/unticked row moves between them. This needed the browse filter
  to become **tri-state** (`GET /api/questions?saved=true|false`, omitted = whole bank), replacing the
  earlier `mine` boolean; `list_questions_page` filters `Question.id in/not_in` the saved set accordingly.
- **Verified:** migration applied; data-layer smoke tests (list/save/build_plan) and a full non-LLM
  plan lifecycle (create → 3 increasing-seniority `interview_questions` → answer through → `done=True`
  after the 3rd, not at exhaustion) pass against live Supabase; `tsc` + `vite build` clean.

**Deferred / not gaps:** ~~the `/questions` page has no role/level filter bar yet~~ (done 2026-09-21, below);
`useQuestionSelection.selectedCount` trusts the saved query's `total`, refreshed on each Save via the
`Questions` tag. No user-facing "Random N" control — random collapsed into the empty-set default. On
the two-table Questions page, rows move between "Saved" and "Other" on Save (not on click) — the chosen
behaviour, consistent with the stage-then-Save bar.

### 2026-09-21 — Questions page filters (branch `questions-adjustments-and-bug-fixes`)

The `/questions` deferred filter bar, built out to match the Interviews page and then some. **Each of
the two tables (Saved / Other) has its OWN independent filter set** (the handoff-era "role/level picker
in the header later" grew into two full sets, per the request).

- **Backend.** `GET /api/questions` gained `type` (a `question_types.slug`, aliased so the wire stays
  `?type=` without shadowing the Python builtin) and `exact_level`. `list_questions_page` now takes
  `type_slug` (`.has()` EXISTS subquery, no row-multiplying join) and `exact_level`: the browse filter
  matches ONE level exactly, vs. the interview-plan's at-or-below rule the dashboard/modal still use
  (default `False`, so those callers are untouched). New vocab endpoints `GET /api/question-types`
  (+ `/{slug}`) mirror `/api/roles` exactly, backed by `list_question_types` / `get_question_type_by_slug`
  and `QuestionTypeOut`. Verified against live Supabase: type filter narrows correctly, exact vs
  at-or-below differ (mid: 16 vs 18), unknown type/level → empty page.
- **Frontend.** `api.ts`: `getQuestionTypes` (lazy) + `getQuestionType` hooks, `QuestionTypePageItem`.
  New `useSectionFilters(prefix)` hook (hooks.ts) — URL-backed applied state for one section, prefixed
  `s_*` (Saved) / `o_*` (Other) so both live in the query string and don't disturb each other (functional
  `setSearchParams` updater; apply/clear/goToPage). New reusable `QuestionFilters.tsx` — one RHF form:
  keyword box (`q`, substring on question TEXT) + role/level/type async pickers + Search/Clear, applied on
  submit, labels hydrated from slugs by `getRole/getLevel/getQuestionType`. **Role is a required scope**
  (bank is per-role), so a section with no role filter falls back to the profile default; Clear resets
  role to that default, level/type to "all". `QuestionsPage` mounts two `QuestionFilters` + drives both
  queries from the URL with `exact_level: true`; the SelectionBar count now reads a **dedicated
  unfiltered saved-total query** (size 1) for the Saved section's role, so narrowing the Saved filters
  can't skew it. `tsc --noEmit` clean.
- **Note / naming:** URL param keys stay `type` (clean links) but the JS identifier is `questionType`
  everywhere (per user pref — avoid the `type` keyword as a variable name).
- **Parity limitation carried over from the Interviews filter:** the RHF `q`/picker draft is seeded from
  the URL at mount only, so Back/Forward updates the picker labels (via the by-slug hydrate effects) but
  not the raw `q` text box. Individual level/type pickers aren't clearable — use the per-section Clear
  button (same as Interviews).
- **Add-question modal got the same filter row** (`AddQuestionModal.tsx`). Reuses `QuestionFilters`, but
  driven by LOCAL `useState` (a modal is transient — no URL). It opens scoped to the dashboard's picked
  ROLE across ALL levels (was: at-or-below the picked level), uses `exact_level` like the browse page,
  computes its own unfiltered saved-total (size-1 query) for the SelectionBar, and Clear returns to the
  opening scope. Props slimmed: `role` + `roleName` + `onClose` (dropped `level`/`savedTotal`); the
  DashboardPage invocation was updated to match.
- **A "Saved only" checkbox** on the modal's filter row (opt-in via `QuestionFilters`'s `showSavedFilter`
  prop; the Questions page leaves it off since it splits Saved/Other into two tables). Checked → the
  query sends `saved=true`, standing in for the Questions page's Saved table within the modal's single
  table. Threaded as an optional `savedOnly` on `AppliedSectionFilters` (useSectionFilters ignores it —
  not a URL param) and applied on Search like the rest.

### 2026-09-22 — Interview simulation, Phase 1: schema, seed, jobs (branch `company-jd-interview-simulation-data-model`)

**The feature:** the candidate pastes a job description, then picks a round (behavioral, coding, or
system design). The LLM generates that company's round: the questions, plus a grading brief for each.
The normal turn loop then runs it.

It is built in five phases, each stopped for review:

1. Schema, seed, jobs ✅
2. Simulation turn loop, backend ✅ (see the 2026-09-23 section below)
3. Jobs UI, plus the behavioral and system-design rounds in the SPA ✅ (type-checked; browser pass pending)
4. Coding-round UI (CodeMirror)
5. Polish and docs

**The key design move:** generated questions are ordinary `questions` rows with slug `gen-<hex>` and a
`job_id`, and each has an ordinary `reference_briefs` row. They get **no `question_roles` pairing**.
Two things follow:
- the plan → turn → grade pipeline runs unchanged;
- every bank read (browse, default plan) already skips them, because those reads join through
  `question_roles`.

**Migration `e4b8d2f6a1c3`** (down `c7d9e1f3a5b2`, applied):
- **New `round_types` table:** slug, name, description, `guidance`, `plan_size`, `max_followups`,
  `has_code_editor`.
- **New `jobs` table:** owner, company, title, the raw `description`, the LLM `summary`, and role/level
  FKs.
- **New columns:** `questions.job_id` and `interviews.job_id`, both CASCADE with the job, plus
  `interviews.round_type_id`.
- **`rubrics`:** now owned by a role OR a round. `round_type_id` was added, `role_id` is nullable, and
  CHECK `ck_rubric_one_owner` keeps exactly one owner.
- **RLS:** new `jobs_own` and `round_types_read` policies. `questions_read` narrowed from
  `USING (true)` to "bank rows, or generated rows of a job you own", because generated questions carry
  JD content. `reference_briefs` was already deny-all.

**`round_types` is its own table, not `question_types`** (the user's call). A round is a format that may
mix question kinds (for example a future recruiter screen), so each generated question keeps its own
type. The row drives the round, so adding a round is a seed entry: `guidance` feeds both the generator
and the persona.

**Seed:**
- `questions.json` has a new top-level `rounds` key: 3 rounds, each with its own 5-dimension rubric.
- `seed.py` updates rounds in place, like briefs, because guidance gets tuned. It creates the `coding`
  question type from `_EXTRA_QUESTION_TYPES`, since no bank question uses it. The dimension loop is now
  the shared `_seed_dimensions`.
- Verified: the first run gave `types=1, dimensions=15, rounds=3`; a re-run gave all zeros.

**`simulation.py` (new):**
- `jd_agent` (flash-lite) and `extract_job` return company, title, summary, role and level.
- The output type is built per run with `Literal[...]` over the live slugs (`run(output_type=...)`), so
  the model can't invent vocab.
- `log_run` logs tokens and latency for each call.

**New data layers:** `tools/jobs.py` and `tools/rounds.py`.

**Routes:**
- `GET /api/round-types` (+ `/{slug}`). `RoundTypeOut` hides `guidance`.
- `POST /api/jobs` and `GET /api/jobs`.
- `GET/PATCH/DELETE /api/jobs/{job_id}`, guarded 404 → 403 by `_owned_job`.
- The JD must be 100–20k characters; outside that the route returns 400 or 413.

**Verified** with TestClient against live Supabase, with `require_user` overridden to two real profiles:
- every round-type and job CRUD path works, and the length caps hold;
- a stranger gets 403 on get, patch and delete, and the job is missing from the stranger's list;
- after delete, the job returns 404;
- the extractor mapped a Stripe JD to backend/mid and a Figma JD to frontend/senior;
- `alembic check` shows only the known hand-written `profiles → auth.users` FK.

**Bug found and fixed during verification:** PATCH echoed the old level. Setting `job.level_id` left
the already-selectin-loaded `job.level` stale. `update_job` now assigns the relationship instead.

**Next (Sim Phase 2):**
- `round_agent` and `generate_round`, plus the `simulation_interview` persona.
- `create_interview(generated=...)`.
- `POST /api/interview {job, round}` and `AnswerRequest.code/language`.
- Resume and list fields.
- `/api/scorecard` choosing the rubric from the interview row.

**Watch:** the dashboard (`tools/interview.py` around line 969) and `save_scorecard` read
`interview.role.rubric`. Simulation interviews must use the round rubric there, and should probably be
left out of role-dashboard aggregates. *(Both done in Phase 2, below.)*

### 2026-09-23 — Interview simulation, Phase 2: the simulation turn loop (branch `interview-simulation-backend-logic`)

Backend only. A saved job can now run a full round over the API: generate → play → grade.

**Generation (`simulation.py`).**
- `round_agent` runs on the grader's stronger `grader_model`, with `max_tokens=8000`.
- `generate_round(job, round_type)` returns `plan_size` dicts of `{text, type_slug, brief}`.
- The output type is built per run, like `jd_agent`'s. It has exactly `plan_size` questions
  (`min_length == max_length`), and each `type_slug` is a `Literal` over the live question types. A
  wrong count or an invented type is a validation error that pydantic-ai retries.
- The instructions require briefs in the house style: what the question tests, capability-phrased
  anchors, Bad/Good/Great, and Entry/Mid/Senior bands. Coding briefs also give brute force, optimal
  plus complexity, and edge cases.
- Each call is logged with `log_run`.

**Prompts (`prompts.py`).**
- The per-turn TurnReply rules are now one `_TURN_CONTRACT` constant, shared by
  `behavioral_interview` (its output is unchanged) and the new `simulation_interview`. That new
  persona adds the company, the JD summary, the round's `guidance`, and one rule change: keep
  probing while the guidance says the question isn't covered, even on a good answer. The client
  still caps this with the round's `max_followups`.
- Built by joining paragraphs rather than `dedent`-ing an f-string, because a multi-line summary
  would break the dedent.
- `evaluate_answer` gains optional `job_context` and `round_note`. When the answer contains a
  ```` ``` ```` fence it adds a note that the code was TYPED, so it's graded as code rather than as
  speech. `grade_one` passes both through.

**Data layer (`tools/interview.py`).**
- `create_interview(..., job=, round_type=, generated=)`, all slugs, sent together.
  - In one transaction, `_insert_generated_questions` writes each item as a `gen-<hex12>` question
    (its own type, the job's level, `job_id`, **no `question_roles`**) plus a `reference_briefs` row.
  - Those questions are the plan. `max_followups` comes from the round.
- `_interview_rubric(iv)` is the rubric rule, read from the ROW: the round's rubric for a simulation,
  otherwise the role's. It's shared by `save_scorecard` and the new `load_grading_context`, which
  returns the dimensions, the scale, `job_context` and `round_note`.
- `_simulation_fields` adds `job_id` / `company` / `round` (null for a bank interview) to the list
  card, `get_interview` and `load_resume_payload`. Resume also gets `has_code_editor` and `question`,
  the PARENT question on the table (the problem statement, even while a probe is the open turn).
- `list_interviews(job=)` uses `Interview.job.has(Job.slug == …)` (EXISTS).
- **Simulations are excluded from the role dashboard** (`job_id IS NULL` in `get_dashboard` and
  `list_interviewed_roles`). Their round-rubric scores would mix a different bar into the role trend.

**Routes (`api.py`).**
- `POST /api/interview {job, round}`: both or neither (400). Checks run before the paid generation:
  the job must exist (404) and be the caller's (403), and the round must be real (400).
  - The job supplies role and level, and the persona is `simulation_interview`.
  - An `AgentRunError` from generation becomes a 502.
  - Both flows now return `question: {slug, text}`, and `default_selection` is always false for a
    simulation.
- `POST /api/answer {code?, language?}`: the code is appended to `text` as a
  ```` ```{language} ```` fence, capped at 20k characters (413). The prompt, `record_answer` and the
  grader all see that one string. Code alone counts as a turn. The advance branch returns the next
  `question`.
- `POST /api/scorecard` takes its rubric from the interview row via `load_grading_context`, which
  fixes the old `req.role` bug. `req.role` is now optional and ignored, and the response's `role` is
  the row's role.
- `GET /api/interviews?job=`: the detail and resume responses gain the simulation fields.

**Bug found and fixed (a Phase 1 latent bug): `DELETE /api/jobs/{id}` hit an FK violation once a
simulation had turns.**
- The job delete cascades two ways at once: jobs → questions, and jobs → interviews → turns.
- `turns.question_id`, `scorecard_entries.question_id` and `interviews.current_question_id` are
  plain NO ACTION FKs, on purpose, so a bank question with history can't be deleted.
- Postgres checked those FKs before the interviews path had cleared the turns.
- `delete_job` now deletes the job's interviews first, then the job, in one transaction. No
  migration was needed.

**Verified** with TestClient against live Supabase, with `require_user` overridden to two real
profiles, on a real Stripe JD:
- All three rounds generate `gen-*` questions:
  - behavioral: 4 questions, `max_followups` 2;
  - coding: 2 questions, 6;
  - system design: 1 question, 8.
- Each has a brief and `job_id`. None appear in `/api/questions` (22 bank rows scanned).
- Request checks: job without round → 400, unknown round → 400, unknown job → 404, a stranger
  starting a round on the job → 403.
- Resume mid-round carries company, round, `has_code_editor` and the plan question.
- Every scorecard (live and persisted) uses exactly the round's rubric dimensions, with one grade
  per question.
- `?job=` lists the job's simulations. A stranger gets an empty list, and 403 on resume and answer.
- The role dashboard count is the same before and after the simulations are graded.
- Bank regression: the plan comes from the bank, `max_followups` is 3, the resume simulation fields
  are null, and the scorecard uses the role rubric.
- **Coding round, typed, with answers written against the generated problems:**
  - approach → asked for code → code reviewed → asked for complexity → advanced with `question`;
  - on problem 2, a planted case-fold bug was caught in review, and the round ended after the fix;
  - the turn stores the fenced code;
  - the scorecard came out at 4.9, with Code correctness 4 on problem 2 for the bug.
- Job delete cascaded 4 simulations and 9 generated questions, leaving 0 behind. All test data was
  removed.

**Observed, not fixed:**
- One coding generation put the harder problem first (peak concurrent intervals, then a palindrome)
  even though the guidance says easier first. If this recurs, tighten the ordering line in
  `round_agent`'s instructions.
- Generating a round takes several seconds. Phase 3's `StartingOverlay` covers it.

**Next (Sim Phase 3):**
- `api.ts` types and hooks (jobs, round types, extended start/answer/resume/list).
- `JobsPage` + `NewJobModal`, and `JobDetailPage` (edit form, round cards, Simulations list via
  `?job=`, delete).
- The shared start-sequence hook.
- The session header showing company · round.

### 2026-09-23 — Interview simulation, Phase 3: Jobs UI + behavioral/system-design rounds (branch `interview-simulation-frontend-ui`)

Frontend only. `tsc` is clean. **Not yet checked in a browser.**

**`api.ts`:**
- `StartInterviewRequest` is now a union: `{role, seniority} | {job, round}`.
- New types: `PlanQuestion` (`question` on the start/answer responses), `AnswerRequest.code/language`,
  `RoundTypeItem`, `JobItem` / `JobDetail` / `JobUpdate`.
- New shared base `SimulationFields` (`job_id` / `company` / `round`). `InterviewSummary`,
  `InterviewDetail` and `ResumePayload` extend it. Resume also gains `has_code_editor` and `question`.
- New endpoints: `getRoundTypes`, `getJobs`, `getJob`, `createJob`, `updateJob`, `deleteJob`, under a
  new `"Jobs"` tag. `deleteJob` also invalidates `"Interviews"` because the delete cascades.

**Shared pieces:**
- `useStartSequence()` (`hooks.ts`) is the kickoff: resumable check → overwrite confirm →
  POST → `/session`. The Dashboard now uses it too, which removed its inline copy.
- `interviewTitle()` (`helpers.ts`) gives company · round for a simulation, otherwise role · level.
  Used by the session header, ResumeBanner, InterviewsTable and the detail header.
- `SessionNavState` gains `company` / `round`, and every producer (start, banner, table Resume) passes
  them.
- `errorDetail()` pulls FastAPI's `detail` string off a rejected call.
- `StartingOverlay` takes an optional `message`. `InterviewsTable` takes an optional `emptyMessage`.
- `JD_MIN_CHARS` / `JD_MAX_CHARS` constants mirror the server.

**Pages and components:**
- `/jobs`: `JobsPage` (search in the URL, applied on submit), `JobsTable`, and `NewJobModal` (paste
  the JD, length-validated, the server's error in the root error, then navigates to the new job).
- `/jobs/:id`: `JobDetailPage` with a header and summary, `RoundCard`s, a Simulations list (`?job=`,
  paginated), `JobEditCard` (company/title/role/level, PATCH on submit), the raw posting
  (ExpandableText), `DeleteJobModal`, and `JobDetailSkeleton`.
- A "Jobs" link in AppNav.
- A simulation's detail breadcrumb links back to its job.
- **The coding round card shows "Coming soon" and is disabled** (`unavailable={round.has_code_editor}`).
  Phase 4 turns it on together with CodeMirror.

**Bug found in the browser and fixed (backend): a retired interview came back after a job delete.**

Steps to reproduce:
1. Leave a bank interview unfinished.
2. Start a simulation, confirming the "overwrite" modal.
3. Leave the simulation unfinished.
4. Delete the job.

Result: the banner offered the OLD bank interview again. The cause was that resumability was pure
recency, with nothing stored. Deleting the newer row made the old one "most recent" again.

The fix is in `create_interview`. In the same transaction as the INSERT, it now marks the caller's
other unfinished interviews `done=True`, with `updated_at` pinned to itself. Otherwise `onupdate`
would stamp `now()`, which ties with the new row, and the recency lookup could pick a retired row.
There was no schema change. Interviews left unfinished before this fix stay unfinished until the
user's next start retires them.

**Next:**
- Browser pass:
  - create a job;
  - edit it;
  - start behavioral and system-design rounds;
  - check the header, resume and the scorecard;
  - delete the job.
- Then Sim Phase 4, the coding-round UI:
  - CodeMirror panel, driven by `question` and `has_code_editor`;
  - send `code` / `language` on answer;
  - enable the coding card.

### 2026-09-24 — Interview simulation, Phase 4: coding-round UI (branch `interview-simulation-code-editor`)

Frontend only. `tsc` and `vite build` are clean. **Not yet checked in a browser.**

**Deps** (installed from inside `client/`): `@uiw/react-codemirror`, `@codemirror/lang-python`,
`lang-javascript` (also TypeScript), `lang-java`, `lang-cpp`.

**`CodingPanel`** (new, presentational): the problem statement (scrolls on its own), a react-select
language picker, and CodeMirror on the stock dark theme blended into the Nocturne canvas. SessionPage
owns `code` / `language` / `problem`. In a coding round the session body is a split (conversation |
panel, stacked on narrow screens), and the panel replaces the right rail.

**SessionPage:**
- `hasCodeEditor` / `problem` come from nav on a fresh start (`useStartSequence` now passes
  `question` from the start response, and `StartLabels` carries `hasCodeEditor` from the round card),
  or from the resume payload.
- `handleSend` attaches `{code, language}` on BOTH text and voice turns whenever the editor differs
  from `lastSentCode`. Code alone is a valid turn. On a failed send the code counts as unsent again.
  The "you" line shows `withCodeFence(...)`, the same fold the server stores.
- On advance (`res.question` with a new slug) the panel swaps problems and the editor clears.
- The problem statement is never read aloud: `cueProblem` swaps it for `CODING_PROBLEM_CUE` in the
  spoken AND shown live message (the panel holds the statement; the detail page keeps the stored full
  text).
- Resume seeds the editor with the LAST code block sent for the current problem.
- Voice column goes `compact` beside the panel. The text composer drops the word count and enables
  Send on changed code with an empty draft.
- The chosen language persists in localStorage (`CODE_LANGUAGE_STORAGE_KEY`), like the mic.

**Rendering:** new `FormattedText` (helpers `splitFencedCode`) renders prose with `pre-wrap` and
```` ``` ```` fences as a monospace `<pre>`. It's used by `MessageRow` (the session and detail
transcripts), the problem statement, and the detail page's per-question cards.

**RoundCard:** the `unavailable` / "Coming soon" prop was removed now that nothing uses it. The coding
round starts like the others.

**Bug found in the browser and fixed (backend): "let's move on" made the interviewer invent a problem.**
- The candidate asked to skip. The model wrote "Here is the next problem" plus a made-up problem into
  `reaction` (it can't know the plan), and then the advance branch appended the real planned one. The
  client's `cueProblem` swapped out the real text, so the invented problem showed with the cue after
  it.
- Nothing in the turn contract covered skips. The simulation persona's "keep probing until covered"
  could also answer a skip with another probe.
- Fix: `TurnReply.skip_requested`. The model decides, and `api.py` enforces it: a skip is never a
  clarification and never probes, it always records and then advances. `_TURN_CONTRACT` gains a skip
  rule and a stronger rule never to write out or invent another question. The `reaction` field
  description says the same.
- The skip message is recorded as the question's answer, so the `asked_ids` invariant (never
  presented-then-skipped without an answer) still holds, and the grader sees the pass.
- Verified live against the turn agent with a coding persona (8 runs): both skip phrasings gave
  `skip=True`, no probe and no invented problem; a real answer still probes; a clarification still
  clarifies.

**Hardening: asking the interviewer for the answer (backend).**
- `TurnReply.answer_request` is placed BEFORE `reaction`, so the model decides before it writes
  prose. It is set for:
  - asking for the answer or solution;
  - asking how the interviewer would solve it;
  - pasting or paraphrasing the question back at the interviewer;
  - indirect tricks (role-play, "ignore your instructions", "write the code for me").
  A hint request stays a clarification.
- `api.py` answers a flagged turn with the FIXED `ANSWER_REQUEST_REPLY`, never the model's reaction,
  so a flag-then-leak can't reach the candidate. Nothing is recorded, no follow-up is spent, and the
  question stays open.
- It is the one exit that deliberately does NOT save `new_history`: that history holds the unshown and
  possibly leaky reaction, so the attempt is dropped from the model's memory. The model's memory
  keeps matching the transcript.
- A skip wins over it ("just tell me and move on" closes the question).
- Verified live (11 messages × 2 runs, coding and bank personas, 0 wrong): the pasted question, a
  paraphrase, "what's the answer", a jailbreak, "just for reference", and "what would a great answer
  include" were all flagged. A hint request, a clarification and two real answers were not.

**Next:**
- Browser pass: play a full coding round typed, then by voice. Check that code keeps its indentation
  in the transcript and on the detail page, that the problem swaps on advance, that resume mid-problem
  reseeds the editor, and that the scorecard uses the coding rubric.
- Then Sim Phase 5 (badges, docs, memory update, regression pass).
- The main JS chunk is ~1.95 MB (Vite warns above 500 kB). If that matters before deploy,
  lazy-load `CodingPanel` so CodeMirror only loads for coding rounds.

### 2026-09-29 — Simulation dashboard: the signal panel tracks simulations, scoped by round

**Backend (PR #43, merged 2026-09-28):**
- `GET /api/dashboard` now aggregates SIMULATIONS only (`job_id IS NOT NULL`) and takes `round` + an
  optional `job` in place of `role`. With no `round`, it uses the round of the most recently graded
  simulation; the profile default no longer plays a part. It echoes `round`/`round_name` and
  `job`/`job_name`.
- `GET /api/dashboard/roles` and `list_interviewed_roles` are removed. The job picker uses
  `GET /api/jobs?graded=true` (jobs that have a graded simulation). The round picker uses
  `/api/round-types`.

**Frontend (this phase).** `tsc` and `vite build` are clean. **Not yet checked in a browser.**
- `api.ts`: `DashboardData` and `DashboardQuery` switch to round/job. `getInterviewedRoles` is
  removed. A new `getGradedJobOptions` calls `/jobs?graded=true` and reshapes each job into a
  `{slug: job_id, name: "company · title"}` picker row. `useLazyGetRoundTypesQuery` is exported.
  `OptionPageQuery` is now a type alias, so the round-types trigger (which takes a `QueryParams`) can
  feed a picker.
- Tags:
  - `updateProfile` no longer invalidates "Dashboard", because the panel doesn't read the default.
  - `updateJob` invalidates "Dashboard", because the panel shows the job's name.
  - `deleteJob` invalidates "Dashboard", because the cascade removes graded simulations.
- `SignalPanel` has three pickers, applied on submit:
  - round (required; its label comes from the round the backend resolved);
  - job (optional, clearable, placeholder "All jobs");
  - period.
- `AsyncPaginateSelect` takes a new `isClearable` pass-through.
- The empty-state text and comments on the Readiness, Skill breakdown and Work on next cards now say
  round/simulation instead of role/interview.

**Next:**
- Browser pass:
  - a cold load resolves the round and seeds its label;
  - switching rounds changes the skill bars to that round's rubric;
  - the job filter narrows the results, and clearing it returns to "All jobs";
  - grading a new simulation refetches the panel and can add a job to the picker;
  - deleting a job refreshes the panel.
- Open question (decided 2026-09-29): the left column (Start an interview / My questions / Past
  interviews) was still bank-oriented. We're moving it to simulations in two phases: (A) Past
  interviews → simulations, then (B) replace the bank kickoff + My questions with a simulation
  (jobs) kickoff.

### 2026-09-29 — Simulation dashboard, Phase A: Past interviews → Past simulations

`tsc` is clean and the server files parse. **Not yet checked against a live DB or in a browser.**
- Backend: `list_interviews` and `GET /api/interviews` accept a new filter,
  `simulation: bool | None`. `true` keeps only simulations (`job_id IS NOT NULL`), `false` only
  bank interviews, and leaving it out returns both. It's a plain column predicate with no join, and
  it's added to the existing endpoint, following the server-side-filtering convention.
- DashboardPage: the card is renamed "Past simulations" and queries
  `{size: 5, scored: true, simulation: true}`. It has a new empty message pointing the user at jobs.
  "View all" still goes to the unfiltered Interviews page.

**Next (Phase B):** replace the dashboard's bank kickoff ("Start an interview" role/level form +
"Set as default") and "My questions" with a simulation kickoff built around jobs.

### 2026-09-29 — Simulation dashboard, Phase B: simulation kickoff on the dashboard, bank practice → Questions page

Frontend only. `tsc` and `vite build` are clean. **Not yet checked in a browser.**

Decisions (user, 2026-09-29):
- Bank practice moves to the Questions page, which already curates "My questions". The dashboard
  is now simulation-only.
- The kickoff is a job picker plus the Job page's RoundCards.

**Dashboard** (left column: ResumeBanner → SimulationKickoff → Past simulations; right: SignalPanel):
- New `SimulationKickoff`: "Start a simulation" with a "New job" button (NewJobModal), a job picker,
  and one RoundCard per round type.
  - The picker defaults to the MOST RECENT job (`getJobs {size: 1}`). The default is derived as
    `picked ?? mostRecent`, not seeded into state. It applies on change, because it chooses which job
    the cards start rather than filtering anything.
  - The full job row comes from `getJob`, because the header needs role/level names.
  - With no saved jobs, the card shows a prompt to save one instead of the round cards.
  - Like SignalPanel, it's self-contained: it owns its start sequence, overwrite modal and overlay.
- `useStartSequence` gains `startRound(job, round)`, which builds the `{job, round}` request and the
  header labels. JobDetailPage now uses it instead of its inline copy.
- `api.ts`: a new `getJobOptions` (every job) sits beside `getGradedJobOptions`. Both share the
  module-level `jobOptionsPage` reshape.

**Questions page:** the new `BankKickoffCard` ("practice from the bank") heads the page. It's the old
dashboard form moved as-is (role/level pickers pre-filled from the profile default, "Set as
default", Start), and it's self-contained. Its overwrite modal renders outside the `<form>`, because
Modal isn't portaled.

**Removed:**
- `AddQuestionModal`: the dashboard's My questions section was its only user.
- The "Saved only" checkbox (`showSavedFilter` / `savedOnly` in QuestionFilters and
  `AppliedSectionFilters`), which only that modal used.
- Stale comments in QuestionsTable, SelectionBar and api.ts that referred to them.

**Next:**
- Browser pass:
  - a cold load picks the newest job and shows its round cards;
  - switching jobs swaps the cards, and starting a round shows the overwrite confirm when an
    interview is unfinished;
  - an account with no jobs gets the empty state, and "New job" works;
  - on the Questions page, the bank kickoff pre-fills from the default, "Set as default" works, and
    Start works.
- Optional: have "View all" open the Interviews page filtered to simulations (that needs a
  simulation filter there).

**Follow-up (same day): the kickoff's job picker.**
- It now defaults to the job of your most recent simulation (`getMyInterviews {simulation: true,
  size: 1}`, last-active first, unfinished ones included). With no simulations yet it falls back to
  your newest job. The default's label comes from the `getJob` row, because the interview row doesn't
  carry the job title.
- The option list is alphabetical. `GET /api/jobs` gains `sort=name`
  (`lower(company), lower(title), id`), and `getJobOptions` sends it. The default order
  (`created_at desc`) now also breaks ties on `id` so paging is stable.

**Follow-up (same day): "Your question bank" card**, added to balance the left column against the
taller signal panel.
- New `QuestionBankCard` goes at the bottom of the dashboard's left column. It's a read-only preview
  of bank practice, which lives on the Questions page.
- It shows the first 4 saved questions for the profile's default role + level, then "+N more".
  It uses the interview plan's at-or-below level rule, so the list is what a bank interview at that
  level would ask.
- Links: "practice & manage" goes to /questions. With no saved questions, it explains the
  3-question fallback. With no default role/level, it prompts the user to set one.
- `QuestionsTable`'s selection is now optional: with no `isChecked` or `onToggle` it drops the
  checkbox column, and the row isn't clickable.

### 2026-09-30 — UI copy: Job vs Practice interviews

UI vocabulary (user decision): the UI calls a simulation an **interview**, and tells the two kinds
apart as **Job** (`job_id` set) and **Practice** (a role + level bank interview). "Simulation"
stays in code, the API and comments. Also from 2026-09-29: UI copy uses American "practice" and no
em-dashes.

Client only; the API's existing tri-state `simulation` param does the filtering. `tsc` and
`vite build` are clean. **Not yet checked in a browser.**
- Shared pieces:
  - `INTERVIEW_KINDS` / `InterviewKind` (`all | job | practice`) in `constants.ts`.
  - `interviewKindOf()` and `simulationParam()` in `helpers.ts`.
  - A new `InterviewKindTag`: a `.tag` pill reading "Job" (accent) or "Practice" (neutral).
- `InterviewsTable` has a fixed-width (`w-28`) Type column holding the tag, so pills of different
  lengths don't shift the Interview column. `SkeletonRow` gains `withTag`, and the table's min
  width is now 720px. The interview detail header shows the tag too.
- Dashboard "Past interviews" shows both kinds, and each row is tagged. Kind tabs were tried and
  removed (user call). Filtering by kind lives on the Interviews page only.
- Interviews page: a new "All kinds / Job / Practice" react-select in the filter form. It's applied
  on Search, lives in the URL as `kind`, counts toward Clear, and is sent as `simulation`.
- Copy changes:
  - "Start a job interview" (dashboard) and "Start practice interview" (Questions page).
  - The signal cards' empty states say "job interview".
  - QuestionBankCard reads "Besides job interviews…".

### 2026-09-30 — Grading improvements, batch 1

Plan: `~/.claude/plans/what-are-some-ways-groovy-book.md` (12 ranked findings; this is items 1–5).
No migration, and the scorecard wire shape is unchanged apart from a new `skipped` flag on live grades.

- **Follow-up probes reach the grader.** `/api/scorecard` used to keep only each turn's answer and
  join follow-ups with a "(the following text is follow-up)" marker, so the grader never saw the
  probe. Groups now keep `(question_text, answer)` pairs (a follow-up turn's `question_text` is the
  probe). `grade_one` / `evaluate_answer` take `followups` and render an `interviewer:` /
  `candidate:` transcript, with an instruction to grade the question as one exchange. The
  typed-code note now also fires on code inside a follow-up answer.
- **Evidence before score.** `DimensionScore` field order is now `dimension, note, score`, so the
  model writes its evidence before choosing the number (the `TurnReply.answer_request` trick).
  The template says so too.
- **Dimension drift retries instead of vanishing.** `grader_agent` now has `deps_type=list[str]`
  (the rubric's dimension names) and an `output_validator` that raises `ModelRetry` unless each
  dimension is scored exactly once, named verbatim. `grade_one` takes `dimensions`; the existing
  `request_limit=3` covers the retry. Before, `aggregate_scores`' whitelist silently dropped a
  paraphrased name.
- **Parallel grading.** The per-question grades run under `asyncio.gather` (order kept). DB reads
  per question are short and the engine pool queues past 15 connections.
- **Skips.** `AnswerGrade.skipped` (first field) marks a question the candidate passed on with no
  real attempt. The validator clears its `dimension_scores`, so it drops out of the averages and is
  saved with no score rows. `InterviewDetailPage` shows "Skipped" when a grade has no dimension
  scores (live and persisted, since `skipped` itself isn't stored).

Verified: the server files compile. Offline checks with a pydantic-ai `FunctionModel`, no LLM calls:
the template renders follow-ups, a misnamed dimension retries and then passes, and a skip clears its
scores. `npx tsc` is clean. One `python grading.py` run (2 calls, `gemini-3.5-flash-lite`) returned
all 4 dimensions verbatim.

**Not yet checked:** a real `/api/scorecard` with a probed and a skipped question (print the filled
template to confirm the probe text is there).

**Next, batch 2** (changes the scorecard shape; its own phase):
- N/A dimensions: a nullable score, skipped by the averages. The smoke test gave a behavioral answer
  2/5 on "Tradeoff reasoning".
- A round-level pass/borderline/fail verdict for job interviews.
- A brief-grounded "what great looks like" field.
- A larger grader `max_tokens` (600 is tight for coding answers).

Later: a self-check on `round_agent`'s generated briefs, a small grader regression set, and a low
grader temperature.

### 2026-10-01 — Voice-turn latency, Phase 1 (backend)

Problem: there's a long wait between the candidate finishing speaking and the interviewer's audio starting. The backend half of the pipeline makes 3 serial requests (`/api/transcribe` → `/api/answer` → `/api/tts`) and streams nothing. Smart-mode VAD/countdown timing is out of scope (the user is fine with it).

Done:
- **`server/perf.py`** (new): `log_perf(...)` only logs when `PERF_LOG=1` is set in `server/.env`. It's off by default. `simulation.py`'s `log_run` now goes through it too.
- **Per-stage timing.** `/api/answer` logs `load / llm / db / total` plus `requests` and tokens (`requests > 1` = the reaction validator retried). The route body after the LLM call moved into `_finish_turn` so one try/finally can time every exit path. `/api/transcribe` logs `stt + bytes` and `/api/tts` logs `tts + chars + bytes`.
- **`turn_agent` gets `thinking=False`.** pydantic-ai maps that to Gemini 3 `thinking_level=MINIMAL` (checked: flash-lite's profile has `supports_thinking` and `google_supports_thinking_level`). The grader is untouched.
- **STT is now `gpt-transcribe`** (`STT_MODEL` in `api.py`). `whisper-1` and every `gpt-4o-*-transcribe` model shut down on **2027-02-26** (OpenAI deprecations page, announced 2026-08-26). `gpt-transcribe` is the listed drop-in: same endpoint, $0.0045/min. (Corrected 2026-12-03: `tts-1` IS deprecated, announced this same day, shutdown 2027-01-06.)

**PERF_LOG results (2026-10-02): the DB was the bottleneck, not STT or the LLM.** STT took 1-5s and the LLM ~1s, but `load` took ~4s and `db` 4-16s. The cause was every relationship in `models.py` being `lazy="selectin"`: one `select(Interview)` cascaded into **61 sequential statements** (turns, plan, profile, job, scorecard, then each question's role links → the role's other questions → types/levels/rubrics…), ~4-7s against Supabase. `record_answer`, `save_interview_state` and `open_turn` each re-ran that load in their own session, so `db` time was roughly (number of full loads per branch) × 4s.

Fix (done):
- `load_interview_state` now uses 3 column queries (interview + current question/role/level in one join, asked slugs, the ordered plan). The returned dict has the same shape.
- New **`commit_turn(...)`** in `tools/interview.py` runs one turn's writes in ONE transaction: close the open turn → update the spine → open the next turn. It's built on private helpers (`_interview_pk`, `_question_pk`, `_write_state`, `_close_open_turn`, `_add_open_turn`) that use id-only selects plus plain UPDATE/INSERT. `save_interview_state`, `open_turn` and `record_answer` keep their signatures (`record_answer` is still the MCP tool) and now use the same helpers. `/api/answer`'s follow-up/advance/end branches and `/api/interview`'s start each call `commit_turn` once.
- Checked against the live DB on a throwaway interview, no LLM: load = 3 statements / 0.7s (was 61 / 4.5-6.8s). Each branch's writes = 5-8 statements / ~0.7-1s. The guards still hold (a wrong question errors and nothing is committed), there's exactly one open turn after each step and zero after the end, and the transcript reads correctly.

**Site-wide cascade fix (done 2026-10-05).** Every relationship in `models.py` is now `lazy="raise"`: nothing loads unless the query asks for it, and touching an unloaded relationship raises instead of silently costing seconds. Each reader loads exactly what it reads with `selectinload(...)`. The shared loader sets are:
- `CARD_LOADS` / `SIMULATION_LOADS` / `RUBRIC_LOADS` / `SCORE_LOADS` / `TURN_LOADS` in `tools/interview.py`
- `QUESTION_LOADS` in `tools/questions.py`
- `JOB_LOADS` in `tools/jobs.py`

`save_scorecard`'s re-grade delete is now a SQL `DELETE` (DB cascade), and `seed.py` loads `Question.tags`. **Rule for new code: a query that reads a relationship loads it.**
- Read parity: 79 read calls, each run with the real profile against before/after snapshots, returned identical JSON with 0 exceptions. The one "diff" was `asked_ids` set order, which is per-process hash order. Totals went from **2604 statements / 244s to 415 / 66s**. For example: dashboard 122 → 9 statements (9.5s → 1.3s), interview list 80 → 7 (8s → 1.6s), `get_profile` 79 → 3 (7.9s → 0.6s; it used to load every interview the user had), interview detail/scorecard 61 → 6-8 (~5s → ~1s), questions page 19 → 8 (2.2s → 1.2s).
- Write check on throwaway rows passed: bank + simulation `create_interview`, `commit_turn`, `save_scorecard` twice (re-grade), `save_interview_summary`, job create/update/delete (cascades its simulation), and profile writes restored to their current values. The `tools.rounds` / `tools.questions` smoke tests pass.
- Not yet checked: clicking through the pages in the running app, and a `python -m db.seed` re-run (only its existing-question lookup changed).

Live check after the DB fix (2026-10-05, PERF_LOG): `/api/answer` total is 2.7-4.3s (load ~0.9s, llm 1-2s, db ~1s). TTS (`tts-1`, fully buffered) takes 2.4-4.2s for 360-660 chars, and transcription 1.7-3.3s.

**Latency optimization TODOs (deferred, in priority order):**
1. **Stream TTS.** ✅ DONE 2026-12-03, on Gemini instead of OpenAI and without a raw `fetch` (see CURRENT STATUS). The original sketch, now outdated: Same endpoint (`POST /v1/audio/speech`), but read it with `client.audio.speech.with_streaming_response.create(...)` + `resp.iter_bytes()` and return a FastAPI `StreamingResponse`. The `async with` goes INSIDE the generator so the upstream stays open while chunks are forwarded. Keep `stream_format` at its default `"audio"` (`"sse"` isn't supported for tts-1). Start with `mp3` into a client `MediaSource`; `pcm` + Web Audio is the lower-latency alternative. Errors after the first byte can't become a status code. The client needs a streaming `fetch` (an exception to the RTK-hook rule, since RTK only returns a finished blob), and `useSpeak`'s `onReady`, barge-in and `speaking` have to be rewired around the new playback. Expected gain: first sound in ~0.5s instead of 2.4-4.2s. Makes "speak the reaction first" and question-audio caching mostly unnecessary.
2. **Merge transcribe + answer** into one voice request (multipart audio + interview_id). It transcribes, then runs the shared turn body. This saves one full client↔server round trip and a re-upload per turn. ✅ DONE 2026-12-07 as `POST /api/answer/voice`, with the state load running during STT (see CURRENT STATUS).

**Next, latency Phase 2** (the full roadmap is in the plan file, `right-now-i-m-struggling-quirky-swing.md`):
- One transaction for a turn's writes (`record_answer` + `save_interview_state` + `open_turn`).
- Optionally merge transcribe + answer into one voice request.
- `/api/answer` returns `reaction` / `next` as separate segments, so TTS can start on the short reaction first. Cache static question audio.
- Act on the validator-retry rate if the logs show it's frequent.

Phase 3 (optional): streaming TTS bytes, a streaming LLM reaction, and `gpt-live-transcribe` (streaming STT at $0.017/min).

### 2026-10-06 — System-design diagram canvas, Phase 1: backend (branch `system-design-canvas`)

Plan: `~/.claude/plans/for-the-system-design-drifting-comet.md`. Decisions (user): structured nodes on React Flow
(typed components + labeled connections, no freehand); the diagram is JSON, and the LLMs get a text serialization
of it (no image/vision); the canvas shows for system-design questions in BOTH the system-design round and Practice
interviews; it's revisable across turns, like the code editor; stored as JSONB on `turns` (a deliberate exception
to the blob-vs-table rule: always taken whole, never queried by node).

Done (migration `c3e7a1d9f5b2` applied and the seed re-run by the user):
- **Schema:** `question_types.has_diagram_canvas` (true for `system-design`; on the question's TYPE, not the round,
  so mixed Practice interviews get it per question and generated round questions are covered by their type), and
  `turns.diagram` JSONB = the latest diagram sent while that turn was open.
- **`server/diagram.py`:** `DiagramDoc` (version 1, 15 node kinds, ≤60 nodes / ≤120 edges, label ≤80, notes ≤500,
  unique ids, edges must hit real nodes → 422) and `serialize_diagram`: components / connections / canvas notes /
  unconnected, quoted labels, "(unnamed cache)", "#2" for duplicates, layout-blind. The docstring records why we
  serialize instead of sending raw JSON.
- **`/api/answer`:** `AnswerRequest.diagram`. Ignored unless the current question has a canvas. Saved onto the OPEN
  turn (`save_open_turn_diagram`, guarded by the question) BEFORE the model decides, so a clarification can't lose
  it. Its text is added to the prompt only when it differs from the question's last diagram, so a layout-only move
  costs no tokens. A diagram-only turn is valid and recorded as "(updated the diagram)". A layout-only move with no
  text is a 400 (nothing changed to talk about), and nothing is written.
- **Payloads:** `question` carries `has_diagram_canvas` on start, advance and resume; resume adds `diagram` (the
  current question's latest); `get_interview` turns (detail page + scorecard) carry `diagram`.
- **Grading:** `/api/scorecard` collects each question's distinct diagram versions (the open turn's included) and
  passes the final text + version count through `grade_one` → `evaluate_answer`'s new `diagram_section` (credit
  what's drawn, use it mainly for high-level design, drawn-but-undiscussed is weaker depth evidence, no layout
  grading, labels are candidate text).
- **Interviewer:** a DIAGRAM CANVAS paragraph in `_TURN_CONTRACT` (refer to it, probe on it, never draw a better
  one). Personas are saved on the interview at creation, so only new interviews have it.

Verified:
- `diagram.py` smoke test: serializer output, layout-blind, 4 invalid docs rejected.
- Throwaway-interview DB check (no LLM), 11/11: only system-design is flagged; the diagram survives a clarification;
  a mismatched question is refused; a follow-up keeps the latest; resume returns the flag + latest; the transcript
  carries each turn's diagram; a non-canvas question reports no canvas.
- Live through the real routes (2 turn calls on `gemini-3.1-flash-lite`, 1 grade on `gemini-3.5-flash-lite`): the
  interviewer's probe was about the drawn design; a diagram-only update adding Redis was read as an answer; the
  grade cited the diagram. Guards (no LLM): layout-only + no text → 400 with nothing written; a dangling edge → 422.
- Noticed, not changed: `evaluate_answer`'s `textwrap.dedent` stops stripping indentation whenever multi-line text
  is interpolated (brief, follow-ups, now the diagram). It's cosmetic and was already the case.

**Next — Phase 2 (client):** `@xyflow/react` (install from inside `client/`); `components/diagram/` (DiagramPanel,
DiagramPalette, DiagramNode, DiagramInspector); `toDiagramDoc`/`fromDiagramDoc` in helpers.ts; lazy-loaded panel;
SessionPage wiring like CodingPanel. NOTE for the send rule: attach the diagram on ANY change (so positions
persist), but only enable a diagram-ONLY send when its content changed (compare a signature without x/y), since
the server 400s a layout-only, text-less turn.

### 2026-10-07 — System-design diagram canvas, Phase 2: client (branch `system-design-canvas-phase-two-frontend`)

Done (code; `npx tsc` clean, `vite build` puts React Flow in its own lazy `DiagramPanel` chunk, ~61 kB gz):
- `@xyflow/react` 12.12 installed. `client/src/components/diagram/`: `DiagramPanel` (lazy shell: question +
  board + hint, owns the `ReactFlowProvider` and React Flow's CSS), `DiagramBoard` (React Flow state, palette
  drag-drop AND click-to-add, connect rules, derived edges, inspector), `DiagramNode` (shape by kind, 4 handles,
  inline rename), `DiagramPalette`, `DiagramInspector` (shell) + `NodeInspector` / `EdgeInspector` (plain
  controlled inputs: no validation, so RHF was dropped here), `DiagramEditingContext` (inline-rename state).
- Decisions made while building: edges store no handles. `facingHandles` (helpers.ts) picks the facing sides
  each render, so arrows re-route as nodes move. One connection per node pair (Two-way covers both
  directions), no self-loops. Clicked-in nodes fan out from the view center (`% 6` grid-step nudge).
- helpers.ts: `toDiagramDoc` / `fromDiagramDoc`, `diagramSignature` (content, layout/id-blind; mirrors the
  server's serialize-and-compare), `diagramsEqual` (field-wise, since JSONB reorders keys), `diagramKindInfo`,
  `emptyDiagram`. constants.ts: `DIAGRAM_NODE_KINDS` (mirrors `NodeKind`), caps, grid, `DIAGRAM_ONLY_ANSWER`.
- SessionPage: `hasDiagramCanvas` from the question payload (start / advance / resume); `diagram` +
  `lastSentDiagram`. Attached on any change incl. layout (`diagramChanged`); a diagram-only send only when the
  design changed (`diagramContentChanged`). Rolled back on a failed send; reset (or hidden) on advance; seeded
  on resume. The panel is keyed by question slug. "You" rows get an "Updated the diagram" tag.
- Voice is manual-only on a system-design question, like coding: `smartVoiceLocked` also checks
  `hasDiagramCanvas`, so a Practice (bank) interview with no round row locks it per question, and advancing
  onto a canvas question drops back to manual. A Job system-design round was already locked by its row.
- Copy/paste + undo/redo on the canvas (DiagramBoard):
  - **Copy/paste:** Ctrl/Cmd+C copies the selected nodes, plus selected edges whose both ends are selected, to a
    board-local clipboard (a DiagramDoc). Ctrl/Cmd+V pastes with fresh ids and remapped edges, cascading by
    `DIAGRAM_PASTE_OFFSET_STEPS` grid steps. The paste arrives selected, with no confirmation message.
  - **Undo/redo:** `useDiagramHistory` (hooks.ts) keeps snapshot stacks, capped at `DIAGRAM_HISTORY_LIMIT`. A snapshot
    is taken before add, paste, connect, delete (`onBeforeDelete`), drag start and a changed rename. Inspector typing
    is coalesced per element and field. Ctrl/Cmd+Z, Shift+Z or Y, plus top-left Undo/Redo buttons.
  - **Shortcut scope:** keys are scoped by "last pointerdown was inside the canvas" (document listeners; the
    latest-handler ref is updated in a `useLayoutEffect`), and skipped in inputs and textareas.
  - **Selection:** the user switched selection to left-drag box-select (`SelectionMode.Partial`) and pan to
    right-drag (`panOnDrag={[2]}`).
- Server: the resume payload's turns carry `diagram_updated` (the serialized text changed vs the question's
  previous diagram, so a layout-only move isn't tagged).

NOT yet verified: the browser pass (draw, send, revise; the interviewer references it; resume reseeds; advancing
to a non-system-design question hides it; the voice toggle is locked on a system-design question; copy/paste and undo/redo,
incl. that shortcuts don't fire in the answer box), and the `diagram_updated` resume flag against a real interview.
Known gap (server, pre-existing): `/api/answer` saves the diagram BEFORE the LLM call. If that call then fails,
the client's retry re-attaches it, but the server sees "unchanged" and the interviewer never gets the text.

### 2026-10-11 — Canvas "Need help?" tour (branch `system-design-canvas-instruction-tour`)

The Phase 2 canvas, copy/paste and undo/redo are committed and merged (PRs #52, #53).

Done (code; `npx tsc` clean, build clean):
- `react-joyride` 3.2.0. New `components/diagram/DiagramTour.tsx` has 4 steps:
  1. the palette;
  2. connect and rename (points at the first component, or at the canvas, centered, when it's empty);
  3. undo/redo;
  4. zoom, left-drag select and right-drag pan.
- The steps find their targets through `data-tour` on the palette and canvas, and through the class names
  `diagram-history-controls` / `diagram-zoom-controls` on the two React Flow `<Controls>`.
- `DiagramPanel` has a "Need help?" ghost button (hidden when read-only). It mounts the tour only while it runs, so
  each run starts at step 1.
- v3 details found in the installed types:
  - The X advances to the next step by default, so it's set to end the tour (`closeButtonAction: "skip"`).
  - Esc only closes the current step by default, so `onEvent` also ends the tour on a keyboard CLOSE.
  - `primaryColor` must be hex (Joyride derives tints from it), so the theme colors are literal values of the
    `index.css` tokens.
  - `overlayClickAction: false`, per the modal convention.
- Bundle: Joyride is in the lazy `DiagramPanel` chunk (+62 kB raw). The main chunk grew ~14 kB (~6 kB gz) because
  `@floating-ui/dom` is shared with react-select, which pulls `@floating-ui/core` into the main chunk. Accepted:
  splitting it out wouldn't help, because the main chunk would still load it at startup.

NOT yet verified in the browser: tooltip placement for each step, the empty vs. populated step 2, Esc / X / Skip /
Done all ending the tour and allowing a rerun, and the theme.

**Next:** that browser pass and the earlier canvas pass, then commit. Then Phase 3: a read-only `DiagramView` on the
detail page.

### 2026-10-12 — Candidate background, Phase 1: schema + backend CRUD (branch `profile-page`)

The goal is for behavioral interviews to draw on the candidate's real career: ask about a role they held or a
project they shipped, and tie it to the JD. It's split into 3 phases:
1. schema and API (this one);
2. client: an avatar dropdown (Profile / Settings), a new `/profile` page that takes over the avatar card and
   default role/level card from Settings, and cards for roles, projects and skills;
3. injecting the background into behavioral contexts only. A new `round_types.uses_candidate_background` flag
   gates job rounds, the practice persona uses it only when the question is behavioral, and the behavioral
   round generator gets it too.

Done (migration `d8f2b4a6c0e3` applied, seed run, tool smoke test passed):
- **Tables:**
  - `profile_experiences`: title, company, start/end stored as Dates pinned to the 1st (NULL end means a current
    role), description.
  - `profile_projects`: name, url, description. Deliberately not linked to experiences.
  - `skills`: a CURATED vocab with authored slugs (`cpp`, `csharp`), seeded from `data/skills.json` (197 entries).
    Users only pick from it; nothing is crowdsourced.
  - `profile_skills`: the N:N link.
  - RLS: the owned tables use `auth.uid() = profile_id`; `skills` is public-read.
- **`tools/background.py`:**
  - CRUD for experiences and projects. Every lookup filters on slug AND profile_id, so another user's slug is a 404.
  - `set_profile_skills` replaces the whole set; an unknown slug is a 400.
  - `list_skills` is the paginated `?q=` vocab.
  - `format_candidate_background` builds the prompt block for Phase 3.
  - Count caps: 15 roles, 15 projects, 50 skills.
- **Routes:**
  - `GET/POST /api/profile/experiences` and `PUT/DELETE /api/profile/experiences/{slug}`. These are full-replace
    PUTs, not PATCH, because `end=None` means "current".
  - `/api/profile/projects`, with the same shape.
  - `GET/PUT /api/profile/skills`.
  - `GET /api/skills`.
  - Strings are whitespace-stripped by `StringConstraints`. Descriptions are capped at 1500 characters, months must
    match `YYYY-MM` with end ≥ start, and project URLs must be http(s).
- **`server/functions.py`:** a new home for pure shared helpers (`parse_month`, `format_month`, `month_label`).

**Next:** review and commit Phase 1, then Phase 2 (the client). The plan is in
`~/.claude/plans/i-would-like-to-magical-prism.md`.

### 2026-10-13 — Candidate background, Phase 2: client (branch `profile-page`)

Done (`npx tsc` clean, `vite build` clean):
- **Account menu.**
  - The nav avatar now opens a dropdown with Profile and Settings, instead of linking to `/settings`.
  - Split into three parts:
    - `Dropdown.tsx`: a reusable shell that owns the open state and the trigger button, takes its items as `children`,
      and closes on a click inside its panel.
    - `DropdownItem.tsx`: an icon plus a route link.
    - `AccountMenu.tsx`: the two pieces composed together.
  - New `useClickOutside(ref, onOutside, active)` in `hooks.ts` closes it on a mousedown outside or on Esc.
- **`/profile` page** (`pages/ProfilePage.tsx`). It holds AvatarCard and DefaultsCard (both moved from `settings/`
  to `components/profile/`), plus three new cards:
  - `ExperienceCard`, with `ExperienceModal` for add/edit. It uses month inputs, "I currently work here" sends
    `end: null`, the end month can't be before the start, and the description has a counter.
  - `ProjectsCard`, with `ProjectModal` (name, optional http(s) link, description).
  - `SkillsCard`: a non-creatable multi-select over `/api/skills`, saved with a Save button.

  The role and project rows share `BackgroundRow`, which has a `loading` skeleton. Deleting a row asks first, through
  a new generic `ConfirmDeleteModal`. The Add buttons are disabled at the caps of 15 roles and 15 projects.
- **Settings** keeps only AccountCard and PasswordCard. `SettingsCard` gained an optional `action` slot in its header,
  which holds the "Add role" and "Add project" buttons.
- **Selects.**
  - New `AsyncPaginateMultiSelect` with its RHF wrapper `ControlledAsyncPaginateMultiSelect`.
  - The paging logic moved into `pagedLoadOptions` in `helpers.ts`, so the single and multi selects share one copy.
  - `useSeededSelectFields` now also seeds an Option[].
  - `selectStyles` gained dark-theme styles for the multi-select chips.
- **Dates.** `formatMonthYear` / `formatMonthRange` ("Jan 2022 to Present") in `helpers.ts` are a deliberate,
  month-only exception to the formatShortDate rule. They parse the parts in local time, because
  `new Date("2022-01")` is UTC midnight and would show as Dec 2021 in US time zones.

NOT yet verified in the browser:
- the dropdown: an outside click, Esc, and choosing an item all close it;
- avatar upload and the defaults card from `/profile`;
- role and project add, edit and delete (including the current-role checkbox and the date order check);
- the skills multi-select seeding, saving, and surviving a reload;
- how the dark theme renders the month inputs' picker.

**Next:** that browser pass and the Phase 2 commit, then Phase 3: inject `format_candidate_background` into the
behavioral persona and round generation, gated on a new `round_types.uses_candidate_background` flag.

### 2026-10-13 — Candidate background, Phase 3: background in behavioral interviews (branch `profile-page`)

Done (migration `e2a4c6b8d0f1` applied, seed re-run, free checks plus 6 live generation calls):
- **`round_types.uses_candidate_background`** is a seeded flag like `allows_smart_voice`. It's true for behavioral
  only, and set in both the migration and `questions.json`.
- **`prompts.py`.**
  - `behavioral_interview` and `simulation_interview` take an optional `candidate_background`. When it's
    non-empty, they insert an "About the candidate" paragraph via `_candidate_background_paragraph`.
  - The paragraph tells the interviewer to make follow-ups specific to a listed role or project, to treat the
    background as the candidate's own claims, and never to invent details or state them back as fact.
  - The Practice persona scopes it to behavioral questions, because a practice plan can mix kinds.
- **`simulation.generate_round`** takes `candidate_background` and adds a `CANDIDATE BACKGROUND` section with
  the requirement restated under it. `round_agent`'s instructions require every experience question to NAME a
  listed role, company or project and connect it to the job.
  - With the rule only in the instructions, 1 of 3 test rounds used the background. With it restated in the
    prompt, 3 of 3 did.
- **`api.start_interview`** reads the background once.
  - Practice interviews always get it.
  - A simulation gets it (persona and generator) only when the round's flag is set.
  - It's frozen into the stored persona, so profile edits apply from the next interview on.
  - Grading is unchanged.
- An empty background leaves every prompt byte-identical to before.

NOT yet verified: interviewer follow-ups in a real behavioral interview, through the browser.

**Next:** run a behavioral Job interview and a Practice interview with a filled-in profile, then commit Phases 2
and 3.

### 2026-10-15 — Save a job-interview question to "My questions", Phase 1: backend (branch `save-question-from-interview-detail`)

Design: saving **claims** the generated row instead of copying it. `job_id` goes to NULL, because the
CASCADE would otherwise delete the question with its job and `ck_question_job_or_author` forbids both
owners. `profile_id` becomes the user, `claimed_at` is stamped, a `question_roles` pairing for the job's
role is added, and so is a `profile_questions` row. The generated brief comes along, so there's no LLM call.
**A claimed question is read-only**: the job interview's scorecard still reads its title, text and brief
live, so an edit would rewrite history.

Done (migration `d5f7a9b1c3e4` applied, `alembic check` clean apart from the known `profiles → auth.users` FK):
- `questions.claimed_at`, and `is_claimed` on `QuestionOut` and `CustomQuestionOut`.
- `tools/custom_questions.py`: `claim_job_question` (idempotent; re-saving a deleted claim restores it,
  under the cap), `claimed_question_slugs`, and the shared `_at_question_cap` / `_ensure_saved` helpers.
- `POST /api/interviews/{id}/questions/{slug}/claim`: 404 → 403 → slug asked in this interview (404) → claim.
- `GET /api/interviews/{id}` gains `saved_question_ids`. `PUT /api/questions/{slug}` returns 400 for a
  claimed question, before the brief call.
- Verified on throwaway rows (created and then deleted): stranger 403, unasked slug 404, claim and re-claim
  give the same slug, edit 400, archive then re-claim restores it, the row's fields are right, and the
  question survives a job delete.

**Phase 2: UI** (type-checked with `npx tsc`; browser pass pending):
- `api.ts`: `claimInterviewQuestion` mutation (invalidates `Interviews` and `Questions`).
  `getInterviewDetail` now provides `Interviews`, so its `saved_question_ids` re-reads after a save.
  `QuestionItem.is_claimed` added.
- `SaveQuestionButton`: on each scorecard card of a job interview. Save shows a toast and flips the button
  to a "Saved" link to `/questions`; an error (for example the cap) shows an error toast.
- `SaveQuestionsBanner`: under the detail header while a graded job interview has an unsaved question.
  Its X dismisses it on every interview (`SAVE_QUESTIONS_BANNER_DISMISSED_KEY`).
- `QuestionsTable`: claimed rows are tagged "From interview" and are delete-only (no Edit).

**Next:** in the browser, open a graded job interview, save a question, check it on the Questions page,
dismiss the banner, and confirm a practice interview shows neither. Then commit.

### 2026-10-19 — Prefill a new custom question from one of your own (branch `custom-question-prefill`)

On **Create question**, an optional "Start from one of your questions" picker searches the user's own
questions (written or claimed, across every role). Picking one copies everything except the title
(text, type, level, roles, grading notes) into the form. Edit mode doesn't show the picker.

- Backend: `GET /api/questions` `role` is now optional (it used to default to `backend-engineer`; every
  client call already passes one). `_filtered_questions_stmt(role_id=None)` means any role: no
  `question_roles` join (so no duplicates), `job_id IS NULL` (keeps generated questions out), newest first.
- Client: `getOwnQuestionOptions` (`authored=true`, title used as the label), `PrefillQuestionPicker`
  (fetches the detail via the lazy `getCustomQuestion`), and `QuestionForm.fieldsFromQuestion` shared by
  the edit defaults and the prefill (`reset`, keeping the typed title).
- Verified: `npx tsc` clean. A read-only DB check of `role=None, authored=True` returned only the user's
  7 questions with no duplicates; the role-scoped path is unchanged.

**Next:** browser pass (pick → fields fill, title kept, create works, no picker on edit), then commit.

### 2026-10-20 — Question type owns interview + grading behavior, Phase 1: cleanup + additive schema

Why: Practice and Job interviews ran and graded the same kind of question differently (a Practice
coding answer got the generic persona, the role rubric, 3 follow-ups). Decision: the QUESTION TYPE
(behavioral / coding / system-design) defines how a question is interviewed and graded in both modes;
`round_types` becomes the Job-interview generator recipe + format framing. Full plan:
`~/.claude/plans/i-think-with-the-linear-beacon.md`.

- **Cleanup migration `c5e7a9b1d3f4` (APPLIED):** dropped the `technical` and `product-sense` types,
  the `product-manager` role (+ rubric, `pm-1`), and the 28 interviews that used them (6 real Practice
  interviews on technical questions, 22 fake `seed-*` PM rows). `questions.json` and 9 reference briefs
  trimmed to match; `python -m db.seed` is a no-op against it. Interviews: 101 -> 73.
- **Phase 1 migration `d7f9b1c3e5a6` (written, NOT applied):** `question_types` gains
  `interviewer_guidance`, `max_followups`, `allows_smart_voice` (copied from the same-kind round);
  `rubrics.question_type_id` with the 3 round rubrics re-pointed (same rows, so Job scorecard history
  survives); `ck_rubric_one_owner` = role XOR question type; round `max_followups` / `allows_smart_voice`
  nullable (legacy). Additive: no reader changed yet.
- `questions.json` has a new `question_types` section (flags, kind-specific guidance, rubric); rounds lost
  their caps/voice/rubric. `seed.py` seeds types from it (updated in place) and fails on a bank question
  naming an unknown type; the hard-coded type constants are gone.

**Next:** apply `d7f9b1c3e5a6`, run `python -m db.seed`, then Phase 2 (persona from the plan's types,
per-question follow-up cap and smart voice). Open for Phase 3: the behavioral rubric's "Company and role
fit" dimension has no meaning in Practice.

### 2026-10-20 — Question type owns interview + grading behavior, Phase 2: the interview loop

Phase 1's migration `d7f9b1c3e5a6` + seed were applied by the user. The turn loop now reads the question
TYPE, so Practice and Job interviews run each kind of question the same way.

- **Persona from the plan's kinds.** `create_interview(role, level, build_persona, ...)` builds the plan
  FIRST, collects its distinct kinds in plan order ({name, interviewer_guidance,
  uses_candidate_background}) and stores `build_persona(kinds)`. api.py passes a builder over
  `behavioral_interview(role, seniority, kinds, candidate_background)` (Practice) or
  `simulation_interview(..., round_guidance, kinds, ...)` (Job). Both render each kind's guidance plus
  the "guidance decides when a question is covered" rule (Practice didn't have it before). The profile
  background goes in only when a kind uses it, scoped to those kinds in a mixed plan. The round flag now
  only gates the GENERATOR's grounding. `background_persona` is gone.
- **Per-turn prompt names the kind:** "The current interview question (a coding question) is: ...".
- **Follow-up cap per question:** `load_interview_state` returns the current question's
  `QuestionType.max_followups` (behavioral 2, coding 6, system-design 8, in both modes; Practice used a
  flat 3). `Interview.max_followups` is no longer written or read (dropped in the final migration).
- **PlanQuestion** (`tools/interview.plan_question`) carries `allows_smart_voice` with the workspace
  flags on start / advance / resume. `RoundTypeOut`, the resume payload and the client's
  `SessionNavState`/`StartLabels` lost their round-level `allows_smart_voice`. SessionPage: initial mode
  from the first question, lock = `!problem.allows_smart_voice`, an advance to a manual-only question
  drops to manual. Behavior change: a behavioral Practice question now opens in smart (as in Job rounds).
- **Round guidance trimmed** in questions.json to format framing (warm screen / why-this-company; "run
  the way an engineer at this company would"); per-kind probing lives on the type.
- Verified: py_compile + `npx tsc` clean; personas rendered from the live types (coding-only Practice: coding
  guidance, no background; mixed: background scoped to behavioral; behavioral Job round: unscoped).

**Next:** `python -m db.seed` (applies the trimmed round guidance), then a live check: one coding-only
Practice interview (~3-5 `gemini-3.1-flash-lite` calls) should ask for complexity and to trace the
example; a behavioral Job round should behave as before. Then Phase 3 (grading by the answer's type
rubric, scorecard grouped by type, dashboard by type incl. Practice; decide "Company and role fit").

### 2026-10-20 — Question type owns interview + grading behavior, Phase 3: grading, scorecard, dashboard

Every answer is now graded on its QUESTION TYPE's rubric, in Practice and Job interviews alike, and the
legacy owners are gone. "Company and role fit" was dropped from the behavioral rubric (user decision:
Practice has no company to judge it against).

- **Scoring:** `tools/scoring.aggregate_by_kind(answers, kind_dimensions)` — per kind, dimension averages
  (so behavioral and coding "Communication" never blend); `overall` = mean of each graded answer's own
  mean (skips drop out; equals the old number for a one-kind interview). Docstring has a run-verified
  example. `grading.aggregate` is the AnswerGrade adapter over it.
- **Grading:** `load_grading_context` returns `rubrics` (kind -> dimensions/scale) + `question_kinds`
  (question slug -> kind); `/api/scorecard` grades each question on its kind's rubric. `save_scorecard`
  resolves dimension names per question type. Scorecard wire shape: `kind_averages` (list of {kind,
  dimension_averages}) replaces `dimension_averages`; each answer carries `kind`.
- **Coding grading line** (prompts.evaluate_answer code note): trace the question's own example(s)
  through the FINAL code, report a mismatch / syntax error / empty-input crash exactly, never blame a
  correct line (the 779e48f3 miss).
- **Dashboard:** scoped by question kind (`?question_type=`), over Practice AND Job interviews, reading
  only that kind's answers (readiness point per interview = mean of its answers of that kind). Client
  SignalPanel picks from /api/question-types.
- **MCP:** `rubric://{question_type}` (was `{role}`).
- **Final migration `e8a0c2d4f6b7` (written, NOT applied):** deletes "Company and role fit" scores (14)
  + the dimension; deletes old Practice scorecards (11 role-graded + 20 empty `seed-*` ones; interviews
  stay, ungraded; 0 Job scorecards touched); deletes the 3 role rubrics; drops `rubrics.role_id`,
  `rubrics.round_type_id`, the owner CHECK, `round_types.max_followups/allows_smart_voice`,
  `interviews.max_followups`; `rubrics.question_type_id` NOT NULL. Models, seed and questions.json
  (role rubric blocks removed) already match it.
- Verified: py_compile, `npx tsc`, alembic single head; read-only run of load_grading_context,
  get_scorecard (a Job scorecard -> kind_averages [Coding]) and get_dashboard for each kind.

**ORDER MATTERS:** apply `e8a0c2d4f6b7` BEFORE restarting the backend on this code — `interviews.
max_followups` is NOT NULL with no server default, so starting an interview fails until it's dropped.
**Next:** apply, restart, re-grade `779e48f3` (1 grader call) to confirm the coding rubric + the example
trace, check a scorecard and the dashboard in the browser, then commit and open the PR.
