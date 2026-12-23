# Reference brief — cb-jump-game-ii: "Fewest Jumps to the End"

## What this question is really testing
Can the candidate do greedy BFS by ranges: each jump extends the reachable range as far as possible.

## Concept anchors (demonstrated capability, not keywords)
- **Tracks the current range end and the farthest reach**, adding a jump when the range end is passed.
- **Explains it as BFS levels** over index ranges.
- **Stops before the last index** (no extra jump).
- **States O(n) time, O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** always jumps the maximum from the current index; O(n^2) DP without improvement.
- **Good (3–4):** a correct DP or the greedy.
- **Great (5):** the greedy with the BFS-level explanation.

## Brute-force approach
DP or BFS over indices: O(n^2).

## Optimal approach
Greedy range expansion. O(n) time, O(1) space.

## Edge cases a strong answer handles
A single element (0); exact reaches; large jumps early.

## Leveling bands
- **Entry:** the O(n^2) DP.
- **Mid:** the greedy with a hint.
- **Senior:** the greedy unaided with its argument.
