# Reference brief — cb-burst-balloons: "Burst Balloons for the Most Coins"

## What this question is really testing
Can the candidate find the interval DP by choosing the LAST balloon burst in a range, which makes the subproblems independent.

## Concept anchors (demonstrated capability, not keywords)
- **Pads with 1s at both ends.**
- **Chooses the last balloon k burst between left and right** (exclusive): coins = v[left] x v[k] x v[right] + best(left, k) + best(k, right).
- **Explains why 'last' works and 'first' doesn't** (neighbors are fixed when k is last).
- **States O(n^3).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy smallest-first; DP on the first balloon burst (dependent subproblems).
- **Good (3–4):** a correct memoized interval DP.
- **Great (5):** the 'last balloon' insight explained, bottom-up by length.

## Brute-force approach
Try every bursting order: O(n!).

## Optimal approach
Interval DP choosing the last balloon in each range. O(n^3) time, O(n^2) space.

## Edge cases a strong answer handles
One balloon; zeros; all equal values.

## Leveling bands
- **Entry:** (rarely asked) a memoized search with help.
- **Mid:** the interval DP with the 'last' hint.
- **Senior:** the interval DP unaided with the reasoning.
