"""The eval checks that need no LLM: plain functions over a question's text and the judge's labels.

Free checks, from server/:
    .venv/Scripts/python.exe -m evals.checks
"""
from __future__ import annotations

import re

MAX_EXPLANATION_SENTENCES = 2
MAX_DESIGN_SENTENCES = 3  # the system-design round guidance asks for one to three
# Wording that only appears when the writer is thinking aloud or hasn't settled the rule. Each is a
# phrase seen in a generated example, or a close variant; ordinary words like "or" are left out.
_HEDGES = re.compile(
    r"\b(wait|ah|oops|actually|let's (?:see|look|try|check)|let me|if we (?:take|consider|try)|"
    r"or max\b|depending on (?:whether|how|boundary|the interpretation)|"
    r"if [^.]{0,60}\bconsidered\b|or meeting the condition|correction|re-?check)\b",
    re.IGNORECASE,
)

# Level -> the (lowest, highest) difficulty for the round's first and second question, from the coding
# round's guidance in data/questions.json. LeetCode's scale: 1 Easy, 3 Medium, 5 Hard.
DIFFICULTY_BANDS = {
    "entry": [(1, 1), (1, 3)],  # second: "easy-to-medium", which the bank fills with Easy or Medium
    "mid": [(3, 3), (3, 3)],
    "senior": [(3, 3), (4, 5)],
}


def count_sentences(text: str) -> int:
    return len([s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s])


def find_rambling(explanation: str) -> str:
    """Why an explanation reads as rambling, or "" when it doesn't.

        "The pair sums to 9."                         -> ""
        "Max is 2 depending on boundary inclusion."   -> 'hedge: "depending on boundary"'
    """
    hedge = _HEDGES.search(explanation)
    if hedge:
        return f'hedge: "{hedge.group(0)}"'
    sentences = count_sentences(explanation)
    if sentences > MAX_EXPLANATION_SENTENCES:
        return f"{sentences} sentences"
    return ""


def compare_to_band(level: str, position: int, difficulty: int) -> str:
    """Where a question's difficulty falls for its level and place in the round (0 = asked first).

        ("mid", 0, 1) -> "too easy"     ("mid", 0, 3) -> "in band"     ("entry", 1, 3) -> "too hard"
    """
    low, high = DIFFICULTY_BANDS[level][position]
    if difficulty < low:
        return "too easy"
    if difficulty > high:
        return "too hard"
    return "in band"


def find_repeats(labels: list[str], window: int) -> list[bool]:
    """For one candidate's labels in the order they were asked: was each one already used in the `window`
    questions before it? "none" is a missing label, never a repeat.

        (["two-sum", "coin-change", "two-sum"], window=10) -> [False, False, True]
    """
    repeats = []
    for i, label in enumerate(labels):
        previous = labels[max(0, i - window):i]
        repeats.append(label != "none" and label in previous)
    return repeats


def compare_levels(demand: dict[str, int]) -> dict[str, str]:
    """Whether a higher level's design question was judged more demanding, for each pair of levels.

        {"entry": 2, "mid": 2, "senior": 4} -> {"entry < mid": "tie", "mid < senior": "correct",
                                                "entry < senior": "correct"}
    """
    outcomes = {}
    for lower, higher in (("entry", "mid"), ("mid", "senior"), ("entry", "senior")):
        if demand[lower] < demand[higher]:
            outcome = "correct"
        elif demand[lower] == demand[higher]:
            outcome = "tie"
        else:
            outcome = "reversed"
        outcomes[f"{lower} < {higher}"] = outcome
    return outcomes


if __name__ == "__main__":
    assert find_rambling("The numbers at index 0 (2) and index 1 (7) add up to 9.") == ""
    assert find_rambling("Two 5s and one 1 (5 + 5 + 1) make 11. No pair does.") == ""
    assert find_rambling("They overlap at time 3 (if touching boundaries are considered overlapping).")
    assert find_rambling("Max concurrency is 2 depending on boundary inclusion.")
    assert find_rambling("Taking both weighs 3. Wait, that is over capacity.")
    assert find_rambling("One. Two. Three.") == "3 sentences"

    assert compare_to_band("mid", 0, 1) == "too easy"
    assert compare_to_band("entry", 1, 2) == "in band"
    assert compare_to_band("entry", 1, 3) == "in band"
    assert compare_to_band("entry", 1, 4) == "too hard"
    assert compare_to_band("entry", 0, 2) == "too hard"
    assert compare_to_band("senior", 1, 3) == "too easy"

    assert find_repeats(["a", "b", "a"], 10) == [False, False, True]
    assert find_repeats(["a", "b", "a"], 1) == [False, False, False]
    assert find_repeats(["none", "none"], 10) == [False, False]

    assert compare_levels({"entry": 2, "mid": 2, "senior": 4}) == {
        "entry < mid": "tie", "mid < senior": "correct", "entry < senior": "correct"}
    assert compare_levels({"entry": 5, "mid": 3, "senior": 4})["entry < senior"] == "reversed"
    print("ok")
