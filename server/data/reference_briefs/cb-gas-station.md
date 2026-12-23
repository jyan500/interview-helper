# Reference brief — cb-gas-station: "Gas Station Circuit"

## What this question is really testing
Can the candidate find the one-pass greedy: if the tank goes negative, no station up to here can be the start, so restart after it; and total fuel decides feasibility.

## Concept anchors (demonstrated capability, not keywords)
- **Feasibility**: a circuit exists only if total gas >= total cost.
- **One pass**: when the tank drops below zero, the start must be after the current station.
- **Explains why skipping those stations is safe.**
- **States O(n) time, O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tries every start in O(n^2) without improvement; ignores the total check.
- **Good (3–4):** a correct O(n^2) simulation, or the greedy with a partial argument.
- **Great (5):** the greedy with both arguments (total check and skipping).

## Brute-force approach
Simulate from every start: O(n^2).

## Optimal approach
One pass resetting the start when the tank goes negative, plus a total check. O(n).

## Edge cases a strong answer handles
One station; total exactly equal; the start being the last station.

## Leveling bands
- **Entry:** the O(n^2) simulation.
- **Mid:** the greedy with a hint.
- **Senior:** the greedy unaided with its proof.
