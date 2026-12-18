"""Puts judged runs side by side, one column each. Free: reads the files generate.py and score.py saved.
Coding rounds only.

From server/:
    .venv/Scripts/python.exe -m evals.compare evals/runs/baseline.json evals/runs/ab-thinking.json evals/runs/ab-split.json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from evals.checks import compare_to_band
from evals.score import coding_findings

# One line per finished generator call, written by simulation.log_run.
_CALL = re.compile(r"^(\w+)(?:\[([\w-]+)\])?: input_tokens=(\d+) output_tokens=(\d+) latency=")


def rate(failed: int, checked: int) -> str:
    """(13, 46) -> "13/46 (28%)" """
    if not checked:
        return "-"
    return f"{failed}/{checked} ({failed / checked:.0%})"


def read_log(path: Path) -> dict[str, str]:
    """Calls and tokens of the coding rounds, from the generator's log. A call that failed outright logs
    nothing, so it isn't counted."""
    calls, input_tokens, output_tokens, corrected = 0, 0, 0, 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("example_check corrected"):
            corrected += 1
        call = _CALL.match(line)
        if call and call.group(2) != "system-design":
            calls += 1
            input_tokens += int(call.group(3))
            output_tokens += int(call.group(4))
    return {"Gemini calls": str(calls), "Gemini tokens in": str(input_tokens),
            "Gemini tokens out": str(output_tokens),
            "Writer results the checker changed (rejected drafts included)": str(corrected)}


def summarize(run: Path) -> dict[str, str]:
    """One run's column: row name -> cell."""
    # 1. its coding rounds, with their labels
    all_records = json.loads(run.read_text(encoding="utf-8"))
    all_labels = json.loads(run.with_name(f"{run.stem}-judged.json").read_text(encoding="utf-8"))["questions"]
    records, labels = [], []
    for record, round_labels in zip(all_records, all_labels):
        if record["round"] == "coding":
            records.append(record)
            labels.append(round_labels)

    # 2. the two main measures that count QUESTIONS, where the report counts examples or splits the band
    questions, false_explanation, out_of_band, judge_failed = 0, 0, 0, 0
    for record, round_labels in zip(records, labels):
        for position, label in enumerate(round_labels):
            if "judge_error" in label:
                judge_failed += 1
                continue
            questions += 1
            if any(example["false_claim"] for example in label["examples"]):
                false_explanation += 1
            if compare_to_band(record["level"], position, label["difficulty"]) != "in band":
                out_of_band += 1
    rows = {
        "Questions with a false explanation (as flagged)": rate(false_explanation, questions),
        "Questions outside their level's band": rate(out_of_band, questions),
    }

    # 3. every check in the report
    findings = coding_findings(records, labels)
    for check in dict.fromkeys(f["check"] for f in findings):
        found = [f for f in findings if f["check"] == check]
        rows[check] = rate(sum(f["failed"] for f in found), len(found))

    # 4. how the run itself went (runs saved before `seconds` was recorded have none)
    rows["Rounds that failed to generate"] = rate(sum(1 for r in records if r["error"]), len(records))
    rows["Judge calls that failed"] = str(judge_failed)
    seconds = sorted(r["seconds"] for r in records if "seconds" in r and not r["error"])
    rows["Seconds per round, median / slowest"] = (
        f"{seconds[len(seconds) // 2]:.1f} / {seconds[-1]:.1f}" if seconds else "-")
    rows.update(read_log(run.with_suffix(".log")))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", type=Path, nargs="+", help="files saved by evals.generate, already judged")
    run_paths = parser.parse_args().runs
    columns = [summarize(run) for run in run_paths]

    print(f"| Failures / checked | {' | '.join(run.stem for run in run_paths)} |")
    print(f"|---|{'---|' * len(run_paths)}")
    row_names = dict.fromkeys(name for column in columns for name in column)
    for row_name in row_names:
        print(f"| {row_name} | {' | '.join(column.get(row_name, '-') for column in columns)} |")
