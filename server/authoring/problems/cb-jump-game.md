# Reference brief — cb-jump-game: "Reach the Last Position"

## What this question is really testing
Can the candidate replace a search over jump choices with a single greedy quantity: the farthest index reachable so far.

## Concept anchors (demonstrated capability, not keywords)
- **Tracks the farthest reachable index** while scanning, failing when the scan passes it.
- **Explains why greedy is safe** (every index up to the farthest point is reachable).
- **States O(n) time and O(1) space**, contrasting with O(n^2) DP.
- **Handles a single element** (already at the end) and zeros.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** always takes the maximum jump (greedy on the wrong quantity); exponential recursion.
- **Good (3–4):** a correct DP or the greedy, complexity stated.
- **Great (5):** the O(n) greedy with its correctness argument, and the backwards 'last good index' variant.

## Brute-force approach
DP or BFS over indices marking reachable ones: O(n^2).

## Optimal approach
Scan once keeping the farthest reachable index. O(n) time, O(1) space.

## Edge cases a strong answer handles
One element (true); a 0 at index 0 with more elements (false); zeros that can be jumped over.

## Leveling bands
- **Entry:** a correct DP, or greedy with a hint.
- **Mid:** the greedy unaided with its argument.
- **Senior:** all of Mid, plus the minimum-jumps variant (BFS-like greedy levels).
