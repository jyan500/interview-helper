"""Picks a Job coding round's two problems from the reviewed bank (data/coding_bank.json, seeded by db/seed.py).

Plain code, no LLM: the bank's problems were written and checked offline (server/authoring/), so a round only has
to choose. The rules come from the coding round's difficulty guidance (data/questions.json):

    level    first problem    second problem
    entry    Easy             Easy or Medium (either level, equally likely)
    mid      Medium           Medium
    senior   Medium           Hard

A bank problem's difficulty is its level (Easy = entry, Medium = mid, Hard = senior) and its category (Two Pointers,
Trees, ...) is its one tag. The two problems must have different categories, and neither may be one this candidate
was asked recently. If every problem for a slot was asked recently, the one asked longest ago is used.

The bank is every coding question that belongs to no job and no user. Those have no question_roles pairing, so
Practice and the bank browser don't see them (see db/seed.py).
"""
from __future__ import annotations

import random

from sqlalchemy import and_, select
from sqlalchemy.orm import selectinload

from db.engine import get_session
from db.models import Level, Question, QuestionType

# level -> the levels each slot draws from, in ask order
SLOT_LEVELS = {
    "entry": [["entry"], ["entry", "mid"]],
    "mid": [["mid"], ["mid"]],
    "senior": [["mid"], ["senior"]],
}


def choose(candidates: list[dict], recent_ids: list[int], rng: random.Random) -> dict | None:
    """One candidate: a random one not asked recently, else the one asked longest ago. `recent_ids` is newest
    first, so a later position means asked longer ago.

        recent_ids = [7, 3]; candidates with ids 3 and 7 only -> the one with id 3
    """
    if not candidates:
        return None
    fresh = [c for c in candidates if c["id"] not in recent_ids]
    if fresh:
        return rng.choice(fresh)
    return max(candidates, key=lambda c: recent_ids.index(c["id"]))


def pick_from(bank: list[dict], level: str, recent_ids: list[int], rng: random.Random) -> list[dict]:
    """The round's problems from `bank` ({id, slug, level, category} dicts), in ask order. Pure, so it can be tested
    without a database.

        level "senior" -> [a Medium problem, a Hard problem in a different category]
    """
    picked: list[dict] = []
    for slot_levels in SLOT_LEVELS[level]:
        # 1. entry's second slot picks a level first, so Easy and Medium are equally likely whatever their counts
        slot_level = rng.choice(slot_levels)
        candidates = [p for p in bank if p["level"] == slot_level]
        # 2. not the same problem or category as an earlier slot
        taken = {p["category"] for p in picked}
        candidates = [p for p in candidates if p["category"] not in taken]
        chosen = choose(candidates, recent_ids, rng)
        if chosen is None:
            return []
        picked.append(chosen)
    return picked


async def load_bank(levels: set[str]) -> list[dict]:
    """The bank's coding problems at these levels, as {id, slug, level, category} dicts. One query, filtered in the
    DB."""
    async with get_session() as db:
        rows = (await db.execute(
            select(Question, Level.slug)
            .join(QuestionType, QuestionType.id == Question.type_id)
            .join(Level, Level.id == Question.level_id)
            .where(and_(QuestionType.slug == "coding", Question.job_id.is_(None), Question.profile_id.is_(None),
                        Level.slug.in_(levels)))
            .options(selectinload(Question.tags))
        )).all()
    bank = []
    for question, level_slug in rows:
        if not question.tags:
            continue  # every seeded bank problem has its category tag; an untagged row isn't one of them
        bank.append({"id": question.id, "slug": question.slug, "level": level_slug,
                     "category": question.tags[0].slug})
    return bank


async def pick_round_questions(level: str, recent_ids: list[int], rng: random.Random | None = None) -> list[str]:
    """The slugs of a coding round's problems for a candidate at `level` (entry / mid / senior), avoiding
    `recent_ids` (question ids they were asked in recent coding rounds, newest first). [] if the bank can't fill the
    round."""
    levels = {slot_level for slot in SLOT_LEVELS[level] for slot_level in slot}
    bank = await load_bank(levels)
    return [p["slug"] for p in pick_from(bank, level, recent_ids, rng or random.Random())]


if __name__ == "__main__":
    # Free checks (no LLM, no DB): .venv/Scripts/python.exe -m tools.coding_bank
    def problem(i, level, category):
        return {"id": i, "slug": f"p{i}", "level": level, "category": category}

    test_bank = [problem(1, "entry", "a"), problem(2, "entry", "b"), problem(3, "mid", "a"), problem(4, "mid", "b"),
                 problem(5, "mid", "c"), problem(6, "senior", "a"), problem(7, "senior", "d")]
    for seed in range(200):
        rng = random.Random(seed)
        for level, (first_levels, second_levels) in SLOT_LEVELS.items():
            first, second = pick_from(test_bank, level, [], rng)
            assert first["level"] in first_levels and second["level"] in second_levels, (level, first, second)
            assert first["category"] != second["category"], (level, first, second)
    # recent problems are skipped while others remain
    for seed in range(50):
        first, second = pick_from(test_bank, "mid", [3, 4], random.Random(seed))
        assert 3 not in (first["id"], second["id"]) or 4 not in (first["id"], second["id"])
        assert first["id"] == 5 or second["id"] == 5
    # when every candidate was recent, the one asked longest ago is used
    only_mid = [problem(3, "mid", "a"), problem(4, "mid", "b")]
    assert [p["id"] for p in pick_from(only_mid, "mid", [3, 4], random.Random(0))] in ([4, 3], [3, 4])
    assert choose(only_mid, [3, 4], random.Random(0))["id"] == 4
    # a slot nothing can fill gives an empty round
    assert pick_from([problem(1, "mid", "a")], "mid", [], random.Random(0)) == []
    # entry's second slot reaches both Easy and Medium
    seconds = {pick_from(test_bank, "entry", [], random.Random(seed))[1]["level"] for seed in range(100)}
    assert seconds == {"entry", "mid"}, seconds
    print("ok")
