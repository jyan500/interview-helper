"""Writes one batch module's problems as authoring/problems/<slug>.json and its briefs as <slug>.md.

A batch module (authoring/batches/batchN.py) holds PROBLEMS, a list of dicts in check_bank.py's problem shape plus
a "brief" (markdown). Writing the code in a .py file keeps it readable; the JSON files stay what check_bank reads.
Level, category and source name come from coding_sources.json, so a batch can't contradict the approved list.

From server/:
    .venv/Scripts/python.exe -m authoring.write_batch batch1
"""
from __future__ import annotations

import argparse
import importlib
import json
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE_KEYS = ("solve", "brute", "random_input", "diagram", "validate", "check_input")


def main(batch: str) -> None:
    sources = json.loads((HERE / "coding_sources.json").read_text(encoding="utf-8"))["problems"]
    by_slug = {source["slug"]: source for source in sources}
    module = importlib.import_module(f"authoring.batches.{batch}")
    for problem in module.PROBLEMS:
        source = by_slug[problem["slug"]]  # a slug outside the approved list fails here
        problem = dict(problem, level=source["level"], category=source["category"],
                       source_name=source["source_name"])
        for key in CODE_KEYS:
            if key in problem:
                problem[key] = textwrap.dedent(problem[key]).strip() + "\n"
        brief = textwrap.dedent(problem.pop("brief")).strip() + "\n"
        path = HERE / "problems" / f"{problem['slug']}.json"
        # The harness spec was added to the JSON files after the batches were written (harness/spec.py), so a
        # batch that doesn't carry one keeps the file's, placed right after the signature as check_bank expects.
        if "harness" not in problem and path.exists():
            existing = json.loads(path.read_text(encoding="utf-8")).get("harness")
            if existing:
                with_spec = {}
                for key, value in problem.items():
                    with_spec[key] = value
                    if key == "signature":
                        with_spec["harness"] = existing
                problem = with_spec
        path.write_text(json.dumps(problem, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (HERE / "problems" / f"{problem['slug']}.md").write_text(brief, encoding="utf-8")
        print("wrote", problem["slug"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("batch", help="module name under authoring/batches, e.g. batch1")
    main(parser.parse_args().batch)
