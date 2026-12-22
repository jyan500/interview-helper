"""Coding rounds from the reviewed bank, in the record shape generate.py saves, so score.py and compare.py can measure
them like generated rounds.

The questions come from the bank's source (authoring/problems/*.json, with the results check_bank.py computed into
authoring/coding_bank.json) and are picked by the app's own picker (tools/coding_bank.py) over the seeded bank, so a
simulated round is what a candidate would get. Reads the DB, writes nothing to it.

    bank_questions()     slug -> question dict (text, statement, examples, ...) for every bank problem
    bank_round(...)      one round's two questions for a level, avoiding a candidate's earlier ones
    difficulty_table()   the judge's ratings against each problem's LeetCode difficulty, for a judged run

From server/ (free): .venv/Scripts/python.exe -m evals.bank evals/runs/bank-all.json
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path

from simulation import render_constraints, render_statement
from tools.coding_bank import load_bank, pick_from

AUTHORING = Path(__file__).resolve().parent.parent / "authoring"


def bank_questions() -> dict[str, dict]:
    """Every bank problem as a generate_round-style question dict, keyed by slug. `statement` is the task, signature
    and constraints without the examples, which is what the judge reads (as generate.py strips them from a generated
    question's text)."""
    checked = AUTHORING / "coding_bank.json"
    if not checked.exists():
        raise SystemExit("authoring/coding_bank.json is missing: run python -m authoring.check_bank first")
    results = {problem["slug"]: problem for problem in json.loads(checked.read_text(encoding="utf-8"))}
    questions = {}
    for slug, checked_problem in results.items():
        source = json.loads((AUTHORING / "problems" / f"{slug}.json").read_text(encoding="utf-8"))
        examples = []
        for example, result in zip(source["examples"], checked_problem["results"]):
            examples.append({"input": json.dumps(example["input"]), "explanation": example["explanation"],
                             "result": json.dumps(result)})
        questions[slug] = {
            "slug": slug, "title": source["title"], "type_slug": "coding", "technique": source["category"],
            "difficulty": source["level"], "text": checked_problem["text"], "examples": examples,
            "statement": f"{render_statement(source)}\n\n{render_constraints(source['constraints'])}",
        }
    return questions


async def load_pickable() -> list[dict]:
    """The seeded bank in the picker's shape ({id, slug, level, category})."""
    return await load_bank({"entry", "mid", "senior"})


def bank_round(pickable: list[dict], questions: dict[str, dict], level: str, recent_ids: list[int],
               rng: random.Random) -> tuple[list[dict], list[int]]:
    """One round's questions for a candidate at `level`, and their ids (for the candidate's history)."""
    picked = pick_from(pickable, level, recent_ids, rng)
    return [dict(questions[p["slug"]]) for p in picked], [p["id"] for p in picked]


def difficulty_table(records: list[dict], labels: list[list[dict]]) -> list[str]:
    """Rows of how the judge rated each LeetCode difficulty (1 Easy, 3 Medium, 5 Hard)."""
    ratings: dict[str, Counter] = {"entry": Counter(), "mid": Counter(), "senior": Counter()}
    for record, round_labels in zip(records, labels):
        for question, label in zip(record["questions"], round_labels):
            if "judge_error" not in label:
                ratings[question["difficulty"]][label["difficulty"]] += 1
    names = {"entry": "Easy", "mid": "Medium", "senior": "Hard"}
    lines = ["| LeetCode difficulty | judge rated 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    for level, counts in ratings.items():
        lines.append(f"| {names[level]} ({sum(counts.values())}) | "
                     + " | ".join(str(counts[score]) for score in range(1, 6)) + " |")
    return lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path, help="a judged run of bank rounds")
    run = parser.parse_args().run
    saved = json.loads(run.read_text(encoding="utf-8"))
    judged = json.loads(run.with_name(f"{run.stem}-judged.json").read_text(encoding="utf-8"))["questions"]
    print("\n".join(difficulty_table(saved, judged)))
