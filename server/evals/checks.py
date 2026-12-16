"""The eval checks that need no LLM: plain functions over a question's text and the judge's labels.

Free checks, from server/:
    .venv/Scripts/python.exe -m evals.checks
"""
from __future__ import annotations

import re

MAX_EXPLANATION_SENTENCES = 2
# Wording that only appears when the writer is thinking aloud or hasn't settled the rule. Each is a
# phrase seen in a generated example, or a close variant; ordinary words like "or" are left out.
_HEDGES = re.compile(
    r"\b(wait|ah|oops|actually|let's (?:see|look|try|check)|let me|if we (?:take|consider|try)|"
    r"or max\b|depending on (?:whether|how|boundary|the interpretation)|"
    r"if [^.]{0,60}\bconsidered\b|or meeting the condition|correction|re-?check)\b",
    re.IGNORECASE,
)


def find_rambling(explanation: str) -> str:
    """Why an explanation reads as rambling, or "" when it doesn't.

        "The pair sums to 9."                         -> ""
        "Max is 2 depending on boundary inclusion."   -> 'hedge: "depending on boundary"'
    """
    hedge = _HEDGES.search(explanation)
    if hedge:
        return f'hedge: "{hedge.group(0)}"'
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", explanation.strip()) if s]
    if len(sentences) > MAX_EXPLANATION_SENTENCES:
        return f"{len(sentences)} sentences"
    return ""


if __name__ == "__main__":
    assert find_rambling("The numbers at index 0 (2) and index 1 (7) add up to 9.") == ""
    assert find_rambling("Two 5s and one 1 (5 + 5 + 1) make 11. No pair does.") == ""
    assert find_rambling("They overlap at time 3 (if touching boundaries are considered overlapping).")
    assert find_rambling("Max concurrency is 2 depending on boundary inclusion.")
    assert find_rambling("Taking both weighs 3. Wait, that is over capacity.")
    assert find_rambling("One. Two. Three.") == "3 sentences"
    print("ok")
