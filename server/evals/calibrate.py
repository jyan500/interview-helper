"""Tests the JUDGE, not the generator: it judges golden.json (stored coding questions labelled by hand)
and this prints where it disagrees with the labels. A check the judge gets wrong here can't be trusted
in a baseline.

In golden.json a null label is a borderline case and isn't scored.

From server/ (2 judge calls per question, so 24 for the whole set):
    .venv/Scripts/python.exe -m evals.calibrate              # all 12
    .venv/Scripts/python.exe -m evals.calibrate --limit 1    # the first one only
    .venv/Scripts/python.exe -m evals.calibrate --saved evals/runs/calibrate-....json    # free: re-compare
"""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from pydantic_ai.usage import RunUsage

from evals.checks import find_rambling
from evals.judge import JUDGE_EFFORT, JUDGE_MODEL, judge_coding, judge_cost

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
MAX_CONCURRENT = 4


async def judge_all(questions: list[dict]) -> list[dict]:
    usage = RunUsage()
    slots = asyncio.Semaphore(MAX_CONCURRENT)

    async def judge_one(question: dict) -> dict:
        async with slots:
            return await judge_coding(question["statement"], question["examples"], usage)

    judged = await asyncio.gather(*(judge_one(question) for question in questions))
    cost = judge_cost(usage)
    print(f"{JUDGE_MODEL} ({JUDGE_EFFORT}): {usage.requests} calls, {usage.input_tokens} in, "
          f"{usage.output_tokens} out, {'cost unknown' if cost is None else f'${cost:.3f}'}")
    return judged


def compare(question: dict, judged: dict) -> list[tuple[str, bool, str]]:
    """One (check, agrees, detail) per label that isn't null. Each defect check compares "was a defect
    reported" with the label; the detail carries the judge's own words."""
    expected = question["expected"]
    low, high = expected["difficulty"]
    rows = [
        ("technique", judged["technique"] in expected["technique"], judged["technique"]),
        ("difficulty", low <= judged["difficulty"] <= high, f"{judged['difficulty']}, expected {low}-{high}"),
    ]
    if expected["missing_rule"] is not None:
        rows.append(("missing_rule", bool(judged["missing_rule"]) == expected["missing_rule"],
                     judged["missing_rule"] or "nothing reported"))

    for i, (example, label, check) in enumerate(
        zip(question["examples"], expected["examples"], judged["examples"]), start=1
    ):
        if label["result_ok"] is not None:
            detail = check["error"] or f"stated {check['stated']}, computed {check['computed']}"
            rows.append(("result_ok", check["result_ok"] == label["result_ok"], f"example {i}: {detail}"))
        for name in ("broken_input", "false_claim", "leaks_method"):
            if label[name] is not None:
                rows.append((name, bool(check[name]) == label[name],
                             f"example {i}: {check[name] or 'nothing reported'}"))
        # rambling is caught by either the text rules or the judge
        if label["rambles"] is not None:
            found = find_rambling(example["explanation"]) or check["rambles"]
            rows.append(("rambles", bool(found) == label["rambles"], f"example {i}: {found or 'nothing reported'}"))
    return rows


def report(questions: list[dict], judged: list[dict]) -> None:
    agreed, total, disagreements = {}, {}, []
    for question, result in zip(questions, judged):
        for name, agrees, detail in compare(question, result):
            total[name] = total.get(name, 0) + 1
            agreed[name] = agreed.get(name, 0) + agrees
            if not agrees:
                disagreements.append(f"- [{name}] {question['title']}: {detail}")
    print("\nAgreement with the labels:")
    for name in total:
        print(f"  {name:13} {agreed[name]}/{total[name]}")
    print(f"\nDisagreements ({len(disagreements)}):")
    print("\n".join(disagreements) or "  none")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="judge only the first N questions")
    parser.add_argument("--saved", type=Path, help="re-compare a saved run instead of calling the judge")
    args = parser.parse_args()

    questions = json.loads((HERE / "golden.json").read_text(encoding="utf-8"))[:args.limit]
    if args.saved:
        judged = json.loads(args.saved.read_text(encoding="utf-8"))
    else:
        judged = asyncio.run(judge_all(questions))
        RUNS.mkdir(exist_ok=True)
        path = RUNS / f"calibrate-{JUDGE_MODEL}-{JUDGE_EFFORT}-{len(questions)}.json"
        path.write_text(json.dumps(judged, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"saved {path}")
    report(questions, judged)
