"""Generates rounds with the REAL generator (simulation.generate_round) for the invented jobs in jobs.json,
and saves them for score.py. Reads the round recipes from the DB and writes nothing to it.

CODING runs as one candidate per level applying to the 4 companies, twice over. Each round is shown that
candidate's recent questions, as the app does, so this measures variety the way a real candidate meets it.
SYSTEM DESIGN runs once per job with no history, so the entry / mid / senior versions of one company differ
only by level and can be compared.

From server/:
    .venv/Scripts/python.exe -m evals.generate --trial    # 1 coding round + 1 design question (~4 LLM calls)
    .venv/Scripts/python.exe -m evals.generate            # 24 coding rounds + 12 design questions (~84 calls)

The coding rounds can also come from an experimental version of the generator (see variants.py):
    .venv/Scripts/python.exe -m evals.generate --variant split --coding-only --name ab-split

Bank rounds (no LLM call: the app's picker over the reviewed bank, see evals/bank.py), and every bank problem once
(one record per problem, so each is judged; round-level checks don't apply to that file):
    .venv/Scripts/python.exe -m evals.generate --variant bank --coding-only --name bank
    .venv/Scripts/python.exe -m evals.generate --all-bank --name bank-all
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path

from pydantic_ai.exceptions import AgentRunError

import random

from evals.bank import bank_questions, bank_round, load_pickable
from evals.variants import generate_split, generate_thinking
from simulation import generate_round, render_examples
from tools.rounds import get_round_type_by_slug

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
LEVELS = ["entry", "mid", "senior"]
PASSES = 2
VARIANTS = {"baseline": generate_round, "thinking": generate_thinking, "split": generate_split}
BANK = "bank"  # picked from the reviewed bank, not written by a generator
RECENT_LIMIT = 10     # the default limit of tools/interview.list_recent_round_questions
EXCERPT_LENGTH = 200  # and its text_excerpt length


def load_jobs() -> dict[str, list[dict]]:
    """jobs.json expanded to level -> its 4 jobs, in the dict shape generate_round takes. Only the title
    and the seniority sentences differ between levels."""
    data = json.loads((HERE / "jobs.json").read_text(encoding="utf-8"))
    jobs = {}
    for level in LEVELS:
        wording = data["levels"][level]
        jobs[level] = []
        for company in data["companies"]:
            jobs[level].append({
                "company": company["company"],
                "title": wording["title"].format(role=company["role"]),
                "summary": company["summary"].format(seniority=wording["seniority"]),
                "level": level,
                "level_name": wording["level_name"],
            })
    return jobs


def recent_questions(past_rounds: list[list[dict]]) -> list[dict]:
    """What list_recent_round_questions would return for a candidate with these past rounds (oldest
    first): newest round first, in ask order within a round, capped at RECENT_LIMIT."""
    recent = []
    for questions in reversed(past_rounds):
        for question in questions:
            recent.append({"title": question["title"], "text_excerpt": question["text"][:EXCERPT_LENGTH]})
    return recent[:RECENT_LIMIT]


async def run_round(job: dict, round_type, recent: list[dict], variant: str = "baseline") -> dict:
    """One generated round as a saved record. A round the generator couldn't produce is recorded with its
    error, since the candidate would have seen a failure."""
    record = {"round": round_type.slug, "company": job["company"], "level": job["level"],
              "variant": variant, "questions": [], "error": ""}
    started = time.perf_counter()
    try:
        questions = await VARIANTS[variant](job, round_type, recent_questions=recent)
    except AgentRunError as exc:
        record["error"] = repr(exc)
        return record
    record["seconds"] = round(time.perf_counter() - started, 2)
    for question in questions:
        # the judge reads the statement apart from the examples, so take them back out of the stored text
        if question["examples"]:
            rendered = "\n\n" + render_examples(question["examples"])
            question["statement"] = question["text"].replace(rendered, "")
        record["questions"].append(question)
    return record


def run_bank_candidate(jobs: list[dict], pickable: list[dict], questions: dict[str, dict],
                       rng: random.Random) -> list[dict]:
    """One candidate's bank rounds, in order, each avoiding the questions picked before it (by id, newest first,
    over the last 100 questions, as the app's kickoff does)."""
    records, recent_ids = [], []
    for job in jobs:
        started = time.perf_counter()
        picked, ids = bank_round(pickable, questions, job["level"], recent_ids, rng)
        records.append({"round": "coding", "company": job["company"], "level": job["level"], "variant": BANK,
                        "questions": picked, "error": "" if picked else "the bank couldn't fill the round",
                        "seconds": round(time.perf_counter() - started, 4)})
        recent_ids = (list(reversed(ids)) + recent_ids)[:100]
        print(f"  coding {job['level']} {job['company']}: {' | '.join(q['title'] for q in picked)}")
    return records


async def run_candidate(jobs: list[dict], round_type, variant: str) -> list[dict]:
    """One candidate's coding rounds, in order: each is shown the ones before it."""
    records, past_rounds = [], []
    for job in jobs:
        record = await run_round(job, round_type, recent_questions(past_rounds), variant)
        records.append(record)
        if record["questions"]:
            past_rounds.append(record["questions"])
        print(f"  coding {job['level']} {job['company']}: "
              f"{record['error'] or ' | '.join(q['title'] for q in record['questions'])}")
    return records


async def main(trial: bool, name: str, variant: str, coding_only: bool, all_bank: bool) -> None:
    if all_bank:
        # every bank problem once, as its own record at its own level
        records = [{"round": "coding", "company": "bank", "level": question["difficulty"], "variant": BANK,
                    "questions": [question], "error": ""} for question in bank_questions().values()]
        path = RUNS / f"{name}.json"
        path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"saved {path}: {len(records)} bank problems")
        return
    coding = await get_round_type_by_slug("coding")
    design = await get_round_type_by_slug("system-design")
    jobs = load_jobs()

    # 1. what to run: each entry of coding_runs is one candidate's jobs, in order
    if trial:
        coding_runs = [jobs["mid"][:1]]
        design_jobs = jobs["mid"][:1]
    else:
        coding_runs = [jobs[level] * PASSES for level in LEVELS]
        design_jobs = [job for level in LEVELS for job in jobs[level]]
    if coding_only:
        design_jobs = []

    # 2. candidates run side by side; one candidate's rounds can't, each needs the last one's questions
    if variant == BANK:
        pickable, questions = await load_pickable(), bank_questions()
        candidates = [run_bank_candidate(run, pickable, questions, random.Random(i))
                      for i, run in enumerate(coding_runs)]
    else:
        candidates = await asyncio.gather(*(run_candidate(run, coding, variant) for run in coding_runs))
    records = [record for candidate in candidates for record in candidate]
    records += await asyncio.gather(*(run_round(job, design, []) for job in design_jobs))

    path = RUNS / f"{name}.json"
    path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    failed = sum(1 for record in records if record["error"])
    print(f"saved {path}: {len(records)} rounds, {failed} failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trial", action="store_true", help="one coding round and one design question")
    parser.add_argument("--name", default=datetime.now().strftime("rounds-%Y%m%d-%H%M"),
                        help="file name for this run, without .json")
    parser.add_argument("--variant", choices=[*VARIANTS, BANK], default="baseline",
                        help="which version writes the coding rounds")
    parser.add_argument("--coding-only", action="store_true", help="skip the system-design questions")
    parser.add_argument("--all-bank", action="store_true", help="every bank problem once, for judging")
    args = parser.parse_args()

    # The generator's own log lines (tokens, examples its checker corrected, drafts it rejected) go to a
    # file beside the run.
    RUNS.mkdir(exist_ok=True)
    os.environ["PERF_LOG"] = "1"
    logging.basicConfig(level=logging.WARNING, filename=RUNS / f"{args.name}.log", encoding="utf-8",
                        format="%(message)s")
    logging.getLogger("uvicorn.error").setLevel(logging.INFO)
    asyncio.run(main(args.trial, args.name, args.variant, args.coding_only, args.all_bank))
