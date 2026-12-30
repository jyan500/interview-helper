"""Load `data/questions.json` into Postgres. A ONE-OFF, run by hand.

    .venv/Scripts/python.exe -m db.seed          (from server/)

WHAT IT'S DOING CONCEPTUALLY: the JSON bank is one nested document; the schema is eleven
flat tables. Seeding is where that reshaping actually happens, so this file is the clearest
statement of how the old shape maps to the new one:

    bank["roles"][slug]                 -> a roles row
      .questions[]                      -> a questions row + a question_roles row pairing it to
                                          this role (the array index becomes that pairing's
                                          sort_order — per-role bank order)
        .type                           -> the question's type_id (must name a question_types entry)
        .level                          -> the question's level_id, via the levels map (Phase D)
        .tags[]                         -> tags rows + question_tags pairings
    bank["question_types"][slug]        -> a question_types row (how a question of that kind is
                                          interviewed) + a type-owned rubrics row + its dimensions
    bank["rounds"][slug]                -> a round_types row (the Job-interview generator recipe)
    data/skills.json[]                  -> a skills row each (the Profile page's skill picker)
    data/coding_bank.json[]             -> a coding question each (level + category tag, NO role pairing),
                                          the bank Job coding rounds pick from; exported from authoring/
      .examples[]                       -> question_examples rows (input + expected, by position)
      .harness                          -> a coding_harnesses row (spec, compare mode, validate code)

Two things about LEVELS and SLUGS the raw bank doesn't spell out:
  - The LEVEL ROWS (entry/mid/senior) are authored HERE, not in the bank — they're a fixed
    ladder, and `rank` gives them an order a string column couldn't hold. Each QUESTION,
    though, names its level in the JSON (`"level": "mid"`), and this script resolves that slug
    to the level_id. A question with no `level` seeds unassigned (NULL). RE-RUNNING the seed
    after adding a level to a question BACKFILLS it onto the existing row (fill-if-missing, see
    the questions loop) — the one place this otherwise-append-only seeder updates in place.
  - SLUGS for question types, tags, and rubric dimensions — derived from their text, so
    "Technical depth / correctness" becomes "technical-depth-correctness". The slug is the
    stable identity; the name stays free to be reworded.

IDEMPOTENT ON PURPOSE. Every insert goes through `_get_or_create`, keyed on the slug, so
running it twice is a no-op rather than a pile of duplicates — which matters because you
will run it again after editing questions.json. What it does NOT do is update or delete:
existing rows are left alone, so a reworded question in the JSON won't overwrite the DB.
Full re-sync is a bigger job (and a destructive one); this is a seeder, not a migration.
"""
from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from db.engine import get_session
from db.models import (
    CodingHarness,
    Level,
    Question,
    QuestionExample,
    QuestionRole,
    QuestionType,
    ReferenceBrief,
    Role,
    RoundType,
    Rubric,
    RubricDimension,
    Skill,
    Tag,
)

_BANK = Path(__file__).resolve().parent.parent / "data" / "questions.json"
# The curated skill vocabulary. Slugs are authored, not slugified, so "C", "C++" and "C#" stay three
# skills (`c`, `cpp`, `csharp`) instead of collapsing to one.
_SKILLS = _BANK.parent / "skills.json"
# The checked coding problems Job coding rounds pick from (written by authoring/export_bank.py).
_CODING_BANK = _BANK.parent / "coding_bank.json"

# The seniority ladder. Not in the JSON — authored here. rank is the ordering Phase D's
# picker and "at or below this level" filtering both need.
_LEVELS = [
    ("entry", "Entry level", 1),
    ("mid", "Mid level", 2),
    ("senior", "Senior", 3),
]



def slugify(text: str) -> str:
    """"Technical depth / correctness" -> "technical-depth-correctness"."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def titleize(slug: str) -> str:
    """"backend-engineer" -> "Backend engineer". A readable default display name; edit the
    row afterwards if you want something better."""
    return slug.replace("-", " ").capitalize()


async def _get_or_create(db: AsyncSession, model, *, slug: str, **fields):
    """Fetch the row with this slug, or create it. Returns (row, created).

    The whole reason this script is safe to re-run. `flush` (not `commit`) sends the INSERT
    so the new row gets its id — which callers need immediately for foreign keys — while
    leaving the transaction open, so a failure halfway through rolls the whole seed back
    rather than leaving it half-applied.
    """
    row = (await db.execute(select(model).where(model.slug == slug))).scalar_one_or_none()
    if row is not None:
        return row, False
    row = model(slug=slug, **fields)
    db.add(row)
    await db.flush()
    return row, True


async def _seed_dimensions(db: AsyncSession, rubric: Rubric, names: list[str]) -> int:
    """Get-or-create a rubric's dimensions in authored order. Returns how many were new.

    Used for each question type's rubric. A dimension slug is unique WITHIN its rubric, not
    globally, so the lookup is scoped to this rubric rather than going through _get_or_create.
    """
    new = 0
    for i, dimension_name in enumerate(names):
        dimension_slug = slugify(dimension_name)
        existing = (
            await db.execute(
                select(RubricDimension).where(
                    RubricDimension.rubric_id == rubric.id,
                    RubricDimension.slug == dimension_slug,
                )
            )
        ).scalar_one_or_none()
        if existing is None:
            db.add(
                RubricDimension(
                    rubric_id=rubric.id,
                    slug=dimension_slug,
                    name=dimension_name,
                    sort_order=i,
                )
            )
            new += 1
    await db.flush()
    return new


def _sync_examples(question: Question, examples: list[dict]) -> int:
    """Make a coding question's example rows match the bank entry's, by position: update the ones that exist, add
    the missing, drop the extra (delete-orphan). Returns how many rows were added. `question.examples` must be loaded.

        examples = [{"input": {"n": 2}, "expected": 2}]  ->  one QuestionExample(position=0, input={"n": 2}, expected=2)
    """
    added = 0
    existing = {example.position: example for example in question.examples}
    kept = []
    for position, entry in enumerate(examples):
        row = existing.get(position)
        if row is None:
            row = QuestionExample(position=position)
            added += 1
        row.input = entry["input"]
        row.expected = entry["expected"]
        kept.append(row)
    question.examples = kept
    return added


def _sync_harness(question: Question, harness: dict) -> int:
    """Make a coding question's harness row match the bank entry's harness ({"spec", "compare", "validate"?}).
    Returns 1 when the row was added. `question.harness` must be loaded."""
    row = question.harness
    added = 0
    if row is None:
        row = CodingHarness()
        question.harness = row
        added = 1
    row.spec = harness["spec"]
    row.compare_mode = harness["compare"]
    row.validate_code = harness.get("validate")
    return added


async def seed() -> None:
    bank = json.loads(_BANK.read_text(encoding="utf-8"))
    created = {"levels": 0, "roles": 0, "types": 0, "tags": 0, "dimensions": 0,
               "questions": 0, "question_roles": 0, "coding_bank": 0, "examples": 0, "harnesses": 0,
               "briefs": 0, "rounds": 0, "skills": 0}

    async with get_session() as db:
        # --- levels: authored, not from the bank ---------------------------------------
        # Keep each level ROW as we create/fetch it: the questions below need to turn their
        # `level` slug ("mid") into a level_id, and this is the map that does it. (The role
        # loop resolves its own role row inline; levels are shared across all roles, so they're
        # resolved once, up here.)
        levels_by_slug: dict[str, Level] = {}
        for slug, name, rank in _LEVELS:
            level_row, was_new = await _get_or_create(db, Level, slug=slug, name=name, rank=rank)
            levels_by_slug[slug] = level_row
            created["levels"] += was_new

        # --- question types + their rubrics ----------------------------------------------------
        # bank["question_types"][slug] -> a question_types row + a type-owned rubric + its dimensions.
        # The type says how a question of its kind is interviewed and graded, in Practice and Job
        # interviews alike. UPDATED IN PLACE like the rounds: the guidance and budgets get TUNED, and
        # re-seeding must pick that up. Dimensions stay get-or-create (see _seed_dimensions).
        types_by_slug: dict[str, QuestionType] = {}
        for type_slug, type_data in bank["question_types"].items():
            fields = {
                "name": type_data["name"],
                "has_diagram_canvas": type_data["has_diagram_canvas"],
                "has_code_editor": type_data["has_code_editor"],
                "uses_candidate_background": type_data["uses_candidate_background"],
                "max_followups": type_data["max_followups"],
                "interviewer_guidance": type_data["interviewer_guidance"],
            }
            qtype, was_new = await _get_or_create(db, QuestionType, slug=type_slug, **fields)
            created["types"] += was_new
            if not was_new:
                for field, value in fields.items():
                    setattr(qtype, field, value)
            types_by_slug[type_slug] = qtype

            rubric_data = type_data["rubric"]
            rubric = (
                await db.execute(select(Rubric).where(Rubric.question_type_id == qtype.id))
            ).scalar_one_or_none()
            if rubric is None:
                rubric = Rubric(question_type_id=qtype.id, scale=rubric_data["scale"])
                db.add(rubric)
                await db.flush()
            created["dimensions"] += await _seed_dimensions(db, rubric, rubric_data["dimensions"])

        for role_slug, role_data in bank["roles"].items():
            # --- role ------------------------------------------------------------------
            role, was_new = await _get_or_create(
                db, Role, slug=role_slug, name=titleize(role_slug)
            )
            created["roles"] += was_new

            # --- questions --------------------------------------------------------------
            for i, q in enumerate(role_data["questions"]):
                # the type must be one authored above (a typo fails loudly, like an unknown level):
                # a type born from a bank string would have no guidance or rubric to interview by.
                qtype = types_by_slug.get(q["type"])
                if qtype is None:
                    raise ValueError(f"question {q['id']!r} names unknown type {q['type']!r}")

                # --- tags, resolved BEFORE the question ---------------------------------
                # Order matters here, and it's the one real async-ORM trap in this file.
                # A relationship is only loaded when a QUERY loads it (selectinload) — nothing
                # loads it for a row we just constructed and flushed, and touching an unloaded
                # one raises (models are lazy="raise"). So the tags are gathered
                # first and handed to the constructor, where no load is needed.
                tags = []
                for tag_name in q.get("tags", []):
                    tag, was_new = await _get_or_create(
                        db, Tag, slug=slugify(tag_name), name=titleize(tag_name)
                    )
                    created["tags"] += was_new
                    tags.append(tag)

                # --- level, resolved from the map built at the top (Phase D) -------------
                # `level` is optional in the JSON: a question with no `level` seeds as
                # unassigned (level_id NULL) and next_question's at-or-below filter skips it
                # until it's given one. A `level` that names no seeded level is a bank TYPO,
                # not a legitimate NULL — fail loudly rather than silently drop the level.
                level_slug = q.get("level")
                if level_slug is not None and level_slug not in levels_by_slug:
                    raise ValueError(
                        f"question {q['id']} has unknown level {level_slug!r} "
                        f"(known: {sorted(levels_by_slug)})"
                    )
                level_row = levels_by_slug.get(level_slug) if level_slug else None

                # tags loaded (relationships are lazy="raise") for the membership check below
                question = (
                    await db.execute(
                        select(Question).where(Question.slug == q["id"])
                        .options(selectinload(Question.tags))
                    )
                ).scalar_one_or_none()
                if question is None:
                    question = Question(
                        slug=q["id"],          # "be-1" — the bank's id becomes the slug
                        type_id=qtype.id,
                        title=q["title"],
                        text=q["text"],
                        level_id=level_row.id if level_row else None,   # Phase D
                        tags=tags,             # writes the question_tags rows
                    )
                    db.add(question)
                    await db.flush()
                    created["questions"] += 1
                else:
                    # this one CAME from the query above, which loaded its tags, so the
                    # membership test is free — new tags on an existing question get added.
                    for tag in tags:
                        if tag not in question.tags:
                            question.tags.append(tag)
                    # PHASE D BACKFILL — the deliberate exception to this seeder's "never touch
                    # existing rows" rule. Levels are a new attribute the first seed didn't set,
                    # so the 5 already-seeded questions have level_id NULL. FILL a missing level,
                    # but never OVERWRITE one already assigned (that would clobber an edit the
                    # same way re-seeding a reworded question would — which is exactly what the
                    # get-or-create philosophy avoids). So re-running the seed after adding levels
                    # to the JSON assigns them to the live rows, and re-running it again is a
                    # no-op.
                    if question.level_id is None and level_row is not None:
                        question.level_id = level_row.id

                # --- the question<->role pairing (N:N) ----------------------------------
                # `role_id`/`sort_order` moved off the question and onto this join row, so the
                # pairing is what actually ties a question to this role — and `sort_order` is
                # per role, from the array position within THIS role's list. Get-or-create keyed
                # on (question, role): re-running is a no-op, and authoring the SAME question slug
                # under a second role in the JSON simply adds a second pairing (the question row
                # itself is reused via the slug lookup above). That's how a question becomes N:N.
                link = (
                    await db.execute(
                        select(QuestionRole).where(
                            QuestionRole.question_id == question.id,
                            QuestionRole.role_id == role.id,
                        )
                    )
                ).scalar_one_or_none()
                if link is None:
                    db.add(
                        QuestionRole(
                            question_id=question.id, role_id=role.id, sort_order=i
                        )
                    )
                    created["question_roles"] += 1

        # --- the coding bank: checked problems that Job coding rounds pick from --------------
        # data/coding_bank.json is EXPORTED by authoring/export_bank.py, which refuses unless every problem
        # passes authoring/check_bank.py, so this is never hand-edited. Each entry becomes a coding question
        # with its level and its category as a tag, and NO question_roles pairing: every bank read (browse,
        # Practice's default plan) joins through that table, so these stay out of Practice until they're
        # deliberately added there.
        # UPDATED IN PLACE, unlike the role questions above: the authoring folder is their source of truth,
        # and a corrected problem must reach the DB on re-seed. Past interviews are safe, since each turn
        # stores the exact prompt it showed (and its code run, the results it got).
        # The examples and the harness (what running a candidate's code reads) are synced the same way.
        coding_type = types_by_slug["coding"]
        for entry in json.loads(_CODING_BANK.read_text(encoding="utf-8")):
            level_row = levels_by_slug[entry["level"]]
            tag, was_new = await _get_or_create(
                db, Tag, slug=slugify(entry["category"]), name=entry["category"]
            )
            created["tags"] += was_new
            question = (
                await db.execute(
                    select(Question).where(Question.slug == entry["id"])
                    .options(selectinload(Question.tags), selectinload(Question.examples),
                             selectinload(Question.harness))
                )
            ).scalar_one_or_none()
            if question is None:
                question = Question(slug=entry["id"], type_id=coding_type.id, title=entry["title"],
                                    text=entry["text"], level_id=level_row.id, tags=[tag], examples=[],
                                    harness=None)
                db.add(question)
                created["coding_bank"] += 1
            else:
                question.title = entry["title"]
                question.text = entry["text"]
                question.level_id = level_row.id
                question.tags = [tag]
            created["examples"] += _sync_examples(question, entry["examples"])
            created["harnesses"] += _sync_harness(question, entry["harness"])
        await db.flush()

        # --- reference briefs (Phase E): authored markdown, one file per question ---------
        # Briefs live as data/reference_briefs/<question-slug>.md, NOT inline in questions.json:
        # they're long-form prose (leveling bands + tiered anchors) that reads and edits far
        # better as markdown than as an escaped JSON string. The FILENAME is the question slug,
        # so "which question owns which brief" is just the directory listing — no mapping to keep.
        #
        # THE ONE PLACE THIS SEEDER UPDATES IN PLACE (besides the Phase D level backfill). The
        # bank is authored once and protected from accidental overwrite; briefs are the opposite —
        # they get TUNED iteratively (thickened wherever the grader drifts, per the plan), so
        # re-seeding after an edit MUST pick up the new text. Create if missing, overwrite if the
        # file changed. Everything else here stays get-or-create.
        #
        # A brief file whose slug names no seeded question is a TYPO (mirrors the level check) —
        # fail loudly rather than silently drop authored work. Path.glob on a missing dir returns
        # nothing, so an empty/absent reference_briefs/ dir is simply "no briefs yet".
        briefs_dir = _BANK.parent / "reference_briefs"
        for brief_path in sorted(briefs_dir.glob("*.md")):
            q_slug = brief_path.stem                 # "be-2.md" -> "be-2"
            brief_text = brief_path.read_text(encoding="utf-8").strip()
            question = (
                await db.execute(select(Question).where(Question.slug == q_slug))
            ).scalar_one_or_none()
            if question is None:
                raise ValueError(
                    f"reference brief {brief_path.name} names unknown question {q_slug!r}"
                )
            existing = (
                await db.execute(
                    select(ReferenceBrief).where(ReferenceBrief.question_id == question.id)
                )
            ).scalar_one_or_none()
            if existing is None:
                db.add(ReferenceBrief(question_id=question.id, brief=brief_text))
                created["briefs"] += 1
            elif existing.brief != brief_text:
                existing.brief = brief_text          # tuned edit — the deliberate in-place update

        # --- round types (interview simulation) -------------------------------------------
        # bank["rounds"][slug] -> a round_types row: the recipe for GENERATING a Job interview. How
        # each question is interviewed and graded comes from its question type, not the round.
        # UPDATED IN PLACE like briefs, not get-or-create-only: a round's guidance gets TUNED (it
        # steers the generator and the interviewer), and re-seeding must pick that up.
        for round_slug, round_data in bank.get("rounds", {}).items():
            fields = {
                "name": round_data["name"],
                "description": round_data["description"],
                "question_guidance": round_data["question_guidance"],
                "interviewer_guidance": round_data["interviewer_guidance"],
                "plan_size": round_data["plan_size"],
                "uses_candidate_background": round_data["uses_candidate_background"],
                "avoids_recent_questions": round_data["avoids_recent_questions"],
                "uses_question_bank": round_data["uses_question_bank"],
            }
            round_type, was_new = await _get_or_create(db, RoundType, slug=round_slug, **fields)
            created["rounds"] += was_new
            if not was_new:
                for field, value in fields.items():
                    setattr(round_type, field, value)

        # --- skills: the curated vocabulary the Profile page picks from ----------------------
        # Users can only PICK skills, never add one, so this list is the whole vocabulary. The
        # display name is updated in place (a casing fix should land on re-seed); the slug is the
        # identity and never changes. Removing an entry here does NOT delete the row.
        for entry in json.loads(_SKILLS.read_text(encoding="utf-8")):
            skill, was_new = await _get_or_create(db, Skill, slug=entry["slug"], name=entry["name"])
            created["skills"] += was_new
            if not was_new and skill.name != entry["name"]:
                skill.name = entry["name"]

        await db.commit()

    print("seeded (new rows):", ", ".join(f"{k}={v}" for k, v in created.items()))


if __name__ == "__main__":
    asyncio.run(seed())
