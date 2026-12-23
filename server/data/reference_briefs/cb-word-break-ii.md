# Reference brief — cb-word-break-ii: "All Sentences From Dictionary Words"

## What this question is really testing
Can the candidate enumerate all splits with memoized backtracking over suffixes, and reason about the exponential output.

## Concept anchors (demonstrated capability, not keywords)
- **Memoizes the sentences for each suffix start.**
- **Uses a set for dictionary lookup.**
- **Discusses why output can be exponential** (and pruning with the yes/no word-break DP first).
- **Builds sentences with single spaces.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns only true/false; recomputes suffixes repeatedly; misses reused words.
- **Good (3–4):** correct backtracking, possibly without memoization.
- **Great (5):** memoized backtracking with the exponential-output discussion.

## Brute-force approach
Try every set of cut positions: O(2^n x n).

## Optimal approach
Memoized recursion over suffix starts. Output-bound.

## Edge cases a strong answer handles
No sentence; a word reused; overlapping dictionary words.

## Leveling bands
- **Entry:** (rarely asked) backtracking with help.
- **Mid:** memoized backtracking after a hint.
- **Senior:** memoized backtracking unaided with pruning.
