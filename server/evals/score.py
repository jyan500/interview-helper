"""Judges a run saved by generate.py and writes a markdown report beside it. The judge's labels are saved
too, so the report can be rebuilt for free after changing a check in checks.py.

From server/ (2 judge calls per coding question, 1 per design question, 1 per company's design trio):
    .venv/Scripts/python.exe -m evals.score evals/runs/baseline.json
    .venv/Scripts/python.exe -m evals.score evals/runs/baseline.json --report-only    # free
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
from collections import Counter
from pathlib import Path

from pydantic_ai.usage import RunUsage

from evals.checks import (
    MAX_DESIGN_SENTENCES,
    compare_levels,
    compare_to_band,
    count_sentences,
    find_rambling,
    find_repeats,
)
from evals.generate import LEVELS, RECENT_LIMIT
from evals.judge import (
    JUDGE_EFFORT,
    JUDGE_MODEL,
    judge_coding,
    judge_cost,
    judge_demand,
    judge_design,
)

HERE = Path(__file__).resolve().parent
MAX_CONCURRENT = 6


# --- JUDGING -------------------------------------------------------------------------------
def design_trios(records: list[dict]) -> dict[str, dict[str, str]]:
    """company -> {level: question text}, for the companies with a design question at all three levels."""
    by_company = {}
    for record in records:
        if record["round"] == "system-design" and record["questions"]:
            by_company.setdefault(record["company"], {})[record["level"]] = record["questions"][0]["text"]
    return {company: texts for company, texts in by_company.items() if len(texts) == len(LEVELS)}


# Coding labels by question, so a question asked in several runs (a bank problem) is paid for once. Keyed by the
# judge model and effort too, so switching judges never reuses another judge's labels.
CACHE = HERE / "runs" / "judge-cache.json"


def cache_key(statement: str, examples: list[dict]) -> str:
    text = json.dumps([JUDGE_MODEL, JUDGE_EFFORT, statement, examples], sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


async def judge_run(records: list[dict]) -> dict:
    """Judge every question. Returns {"questions": labels per record per question, "trios": {company:
    rating}, "usage": ...}. A question whose judge call failed gets {"judge_error": ...}."""
    companies = json.loads((HERE / "jobs.json").read_text(encoding="utf-8"))["companies"]
    domains = {company["company"]: company["domain"] for company in companies}
    usage = RunUsage()
    slots = asyncio.Semaphore(MAX_CONCURRENT)
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    pending = {}  # key -> the task judging it, so a question asked twice in this run is judged once

    async def judge_coding_cached(question: dict) -> dict:
        key = cache_key(question["statement"], question["examples"])
        if key in cache:
            return cache[key]
        if key not in pending:
            pending[key] = asyncio.ensure_future(limited(judge_coding(question["statement"], question["examples"], usage)))
        label = await pending[key]
        if "judge_error" not in label:
            cache[key] = label
        return label

    async def limited(call) -> dict:
        async with slots:
            try:
                return await call
            except Exception as exc:  # one failed call shouldn't lose the calls already paid for
                return {"judge_error": repr(exc)}

    async def judge_record(record: dict) -> list[dict]:
        calls = []
        for question in record["questions"]:
            if record["round"] == "coding":
                calls.append(judge_coding_cached(question))
            else:
                calls.append(limited(judge_design(record["company"], domains[record["company"]],
                                                  question["text"], usage)))
        return await asyncio.gather(*calls)

    trios = design_trios(records)
    labels, ratings = await asyncio.gather(
        asyncio.gather(*(judge_record(record) for record in records)),
        asyncio.gather(*(limited(judge_demand(company, texts, usage)) for company, texts in trios.items())),
    )
    CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "questions": labels,
        "trios": dict(zip(trios, ratings)),
        "usage": {"model": JUDGE_MODEL, "effort": JUDGE_EFFORT, "calls": usage.requests,
                  "input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens,
                  "cost": judge_cost(usage)},
    }


# --- FINDINGS ------------------------------------------------------------------------------
# One finding per thing checked: {check, level, failed, where, detail}. The tables count them and the
# failure list quotes them.
def finding(check: str, record: dict, failed: bool, where: str, detail: str = "") -> dict:
    return {"check": check, "level": record["level"], "failed": failed,
            "where": f"{record['level']}, {record['company']}: {where}", "detail": detail}


def coding_findings(records: list[dict], labels: list[list[dict]]) -> list[dict]:
    found = []
    # level -> [(record, question, label)] in the order that candidate was asked them
    asked = {level: [] for level in LEVELS}
    for record, round_labels in zip(records, labels):
        if record["round"] != "coding":
            continue
        judged = []
        for position, (question, label) in enumerate(zip(record["questions"], round_labels)):
            if "judge_error" in label:
                continue
            judged.append((question, label))
            asked[record["level"]].append((record, question, label))
            title, difficulty = question["title"], label["difficulty"]
            about = f"rated {difficulty} ({label['classic_problem']})"

            # 1. per question
            band = compare_to_band(record["level"], position, difficulty)
            found.append(finding("Too easy for the level", record, band == "too easy",
                                 f"{title} (question {position + 1})", about))
            found.append(finding("Too hard for the level", record, band == "too hard",
                                 f"{title} (question {position + 1})", about))
            found.append(finding("Statement leaves out a rule", record, bool(label["missing_rule"]),
                                 title, label["missing_rule"]))

            # 2. per example
            for i, (example, check) in enumerate(zip(question["examples"], label["examples"]), start=1):
                where = f"{title}, example {i}"
                rambling = find_rambling(example["explanation"]) or check["rambles"]
                found += [
                    finding("Result is wrong", record, check["result_ok"] is False, where,
                            f"input {example['input']}: stated {check['stated']}, computed {check['computed']}"),
                    finding("Result unverified", record, check["result_ok"] is None, where, check["error"]),
                    finding("Example breaks its own rules", record, bool(check["broken_input"]), where,
                            check["broken_input"]),
                    finding("Explanation is false", record, bool(check["false_claim"]), where,
                            check["false_claim"]),
                    finding("Explanation rambles", record, bool(rambling), where, rambling),
                    finding("Explanation gives away the method", record, bool(check["leaks_method"]), where,
                            check["leaks_method"]),
                ]

        # 3. per round: the two questions against each other
        if len(judged) == 2:
            (first, first_label), (second, second_label) = judged
            where = f"{first['title']} / {second['title']}"
            found.append(finding("Both questions use one technique", record,
                                 first_label["technique"] == second_label["technique"], where,
                                 first_label["technique"]))
            found.append(finding("Second question is easier", record,
                                 second_label["difficulty"] < first_label["difficulty"], where,
                                 f"{first_label['difficulty']} then {second_label['difficulty']}"))

    # 4. per candidate: repeats of what the generator was told they'd just been asked
    for entries in asked.values():
        for check, key in (("Repeats a recent technique", "technique"),
                           ("Repeats a recent problem", "classic_problem")):
            repeats = find_repeats([label[key] for _, _, label in entries], RECENT_LIMIT)
            for (record, question, label), repeated in zip(entries, repeats):
                found.append(finding(check, record, repeated, question["title"], label[key]))
    return found


def design_findings(records: list[dict], labels: list[list[dict]]) -> list[dict]:
    found = []
    for record, round_labels in zip(records, labels):
        if record["round"] != "system-design":
            continue
        for question, label in zip(record["questions"], round_labels):
            if "judge_error" in label:
                continue
            title, sentences = question["title"], count_sentences(question["text"])
            found += [
                finding("Reads as a different level", record, label["suits_level"] != record["level"], title,
                        f"suits {label['suits_level']}"),
                finding("Doesn't fit the company", record, bool(label["off_domain"]), title,
                        label["off_domain"]),
                finding("Hands over the requirements", record, bool(label["listed_requirements"]), title,
                        label["listed_requirements"]),
                finding(f"Over {MAX_DESIGN_SENTENCES} sentences", record, sentences > MAX_DESIGN_SENTENCES,
                        title, f"{sentences} sentences"),
            ]
    return found


# --- THE REPORT ----------------------------------------------------------------------------
def failure_table(findings: list[dict]) -> list[str]:
    """Rows of failed/checked per check, one column per level."""
    lines = ["| Check | entry | mid | senior | all |", "|---|---|---|---|---|"]
    for check in dict.fromkeys(f["check"] for f in findings):
        cells = []
        for level in [*LEVELS, None]:
            rows = [f for f in findings if f["check"] == check and level in (None, f["level"])]
            cells.append(f"{sum(f['failed'] for f in rows)}/{len(rows)}" if rows else "-")
        lines.append(f"| {check} | {' | '.join(cells)} |")
    return lines


def failure_list(findings: list[dict]) -> list[str]:
    lines = []
    for check in dict.fromkeys(f["check"] for f in findings if f["failed"]):
        lines += ["", f"### {check}"]
        lines += [f"- {f['where']}: {f['detail']}" for f in findings if f["check"] == check and f["failed"]]
    return lines


def build_report(name: str, records: list[dict], judged: dict) -> str:
    labels, usage = judged["questions"], judged["usage"]
    coding = coding_findings(records, labels)
    design = design_findings(records, labels)
    coding_labels = [label for record, round_labels in zip(records, labels) if record["round"] == "coding"
                     for label in round_labels if "judge_error" not in label]
    generation_errors = [f"{r['round']}, {r['level']}, {r['company']}: {r['error']}" for r in records if r["error"]]
    judge_errors = [label["judge_error"] for round_labels in labels for label in round_labels
                    if "judge_error" in label]
    judge_errors += [rating["judge_error"] for rating in judged["trios"].values() if "judge_error" in rating]

    cost = "unknown" if usage["cost"] is None else f"${usage['cost']:.3f}"
    lines = [
        f"# Eval report: {name}", "",
        f"Judge: {usage['model']} ({usage['effort']}), {usage['calls']} calls, {usage['input_tokens']} tokens "
        f"in, {usage['output_tokens']} out, cost {cost}.", "",
        f"Rounds that failed to generate: {len(generation_errors)}. Judge calls that failed: "
        f"{len(judge_errors)}.",
        *(f"- {error}" for error in generation_errors + judge_errors),
        "", "Every cell is failures / things checked, so 0 is good.",
        "", "## Coding", "", *failure_table(coding),
        "", "**Techniques:** " + ", ".join(
            f"{name} {count}" for name, count in Counter(l["technique"] for l in coding_labels).most_common()),
        "", "**Known problems asked more than once (all candidates):** " + (", ".join(
            f"{name} {count}" for name, count in
            Counter(l["classic_problem"] for l in coding_labels).most_common()
            if count > 1 and name != "none") or "none"),
        "", "**Difficulty ratings:** " + "; ".join(
            f"{level} " + ", ".join(
                f"{len(rated)}x{score}" for score in range(1, 6)
                if (rated := [l for r, ls in zip(records, labels) if r["round"] == "coding" and r["level"] == level
                              for l in ls if l.get("difficulty") == score]))
            for level in LEVELS),
        "", "## System design", "", *failure_table(design),
        "", "**Does a higher level get a more demanding question?** (rated side by side, levels hidden)", "",
        "| Company | entry | mid | senior | entry < mid | mid < senior | entry < senior |",
        "|---|---|---|---|---|---|---|",
    ]
    for company, rating in judged["trios"].items():
        if "judge_error" in rating:
            continue
        demand = rating["demand"]
        cells = [str(demand[level]) for level in LEVELS] + list(compare_levels(demand).values())
        lines.append(f"| {company} | {' | '.join(cells)} |")
    lines += ["", "## Coding failures", *failure_list(coding), "", "## System design failures",
              *failure_list(design)]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path, help="a file saved by evals.generate")
    parser.add_argument("--report-only", action="store_true", help="reuse the saved labels, no LLM calls")
    args = parser.parse_args()

    saved_records = json.loads(args.run.read_text(encoding="utf-8"))
    labels_path = args.run.with_name(f"{args.run.stem}-judged.json")
    if args.report_only:
        saved_labels = json.loads(labels_path.read_text(encoding="utf-8"))
    else:
        saved_labels = asyncio.run(judge_run(saved_records))
        labels_path.write_text(json.dumps(saved_labels, indent=2, ensure_ascii=False), encoding="utf-8")
    report_path = args.run.with_name(f"{args.run.stem}-report.md")
    report_path.write_text(build_report(args.run.stem, saved_records, saved_labels), encoding="utf-8")
    print(report_path.read_text(encoding="utf-8"))
