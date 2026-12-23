# Reference brief — cb-longest-increasing-subsequence: "Longest Increasing Subsequence"

## What this question is really testing
Can the candidate give the O(n^2) DP and, for a strong answer, the O(n log n) patience-sorting idea.

## Concept anchors (demonstrated capability, not keywords)
- **O(n^2) DP**: best[i] = 1 + max best[j] for j < i with nums[j] < nums[i].
- **O(n log n)**: keep the smallest tail of an increasing run of each length; binary search to replace.
- **Explains why the tails array works** (it isn't the subsequence itself).
- **Uses a strict comparison** (bisect_left) for strictly increasing.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy longest run of increasing neighbors; non-strict comparison.
- **Good (3–4):** the O(n^2) DP, correct.
- **Great (5):** the O(n log n) tails solution with a correct explanation.

## Brute-force approach
Try every subsequence: O(2^n).

## Optimal approach
Tails array with binary search. O(n log n) time, O(n) space.

## Edge cases a strong answer handles
All equal; strictly decreasing; one element.

## Leveling bands
- **Entry:** the O(n^2) DP.
- **Mid:** the O(n^2) DP unaided and the O(n log n) idea with hints.
- **Senior:** the O(n log n) solution unaided, plus reconstructing the subsequence.
