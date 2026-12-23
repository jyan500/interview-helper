"""Copies the checked coding bank into the files db/seed.py loads: data/coding_bank.json (one entry per problem) and
data/reference_briefs/cb-*.md (their grading briefs).

Runs the full check first and refuses to export unless every problem in coding_sources.json passes, so the seed can
never pick up an unchecked or half-written bank. From server/:
    .venv/Scripts/python.exe -m authoring.export_bank
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from authoring import check_bank

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


def main() -> None:
    # 1. check everything; the checker writes coding_bank.json with only the passing problems
    check_bank.main([])
    sources = json.loads((HERE / "coding_sources.json").read_text(encoding="utf-8"))["problems"]
    checked = {p["slug"]: p for p in json.loads((HERE / "coding_bank.json").read_text(encoding="utf-8"))}
    # in the approved list but not among the passing problems
    missing = [source["slug"] for source in sources if source["slug"] not in checked]
    if missing:
        raise SystemExit(f"not exported: {len(missing)} problems missing or failing: {missing}")

    # 2. one entry per problem, in the approved list's order (Easy, Medium, Hard)
    bank = []
    for source in sources:
        problem = checked[source["slug"]]
        bank.append({"id": problem["slug"], "title": problem["title"], "level": problem["level"],
                     "category": problem["category"], "text": problem["text"]})
    (DATA / "coding_bank.json").write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. the briefs, named by question slug as the seed expects
    for source in sources:
        shutil.copyfile(HERE / "problems" / f"{source['slug']}.md", DATA / "reference_briefs" / f"{source['slug']}.md")
    print(f"exported {len(bank)} problems to data/coding_bank.json and their briefs to data/reference_briefs/")


if __name__ == "__main__":
    main()
