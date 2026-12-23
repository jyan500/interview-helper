# Reference brief — cb-candy: "Fewest Candies by Rating"

## What this question is really testing
Can the candidate satisfy both neighbor constraints with two greedy passes, left to right and right to left.

## Concept anchors (demonstrated capability, not keywords)
- **Left pass** gives each child one more than the left neighbor when rated higher.
- **Right pass** raises children rated above their right neighbor, keeping the max of both passes.
- **Explains why two passes suffice.**
- **States O(n) time** (O(1)-space slope counting is a stretch).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** one pass only; treats equal ratings as needing more; gives fixed amounts by rank.
- **Good (3–4):** the two-pass solution, correct.
- **Great (5):** two passes with the argument, and the O(1)-space slope method mentioned.

## Brute-force approach
Repeatedly fix violations until none remain: O(n^2).

## Optimal approach
Two greedy passes. O(n) time, O(n) space.

## Edge cases a strong answer handles
All equal; strictly increasing; strictly decreasing; a peak in the middle.

## Leveling bands
- **Entry:** the idea with hints.
- **Mid:** two passes with a hint.
- **Senior:** two passes unaided with the argument.
