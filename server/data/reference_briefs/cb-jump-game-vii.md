# Reference brief — cb-jump-game-vii: "Jumping Along Safe Spots"

## What this question is really testing
Can the candidate avoid O(n x maxJump) by counting reachable indices in a sliding window (or BFS with a moving frontier).

## Concept anchors (demonstrated capability, not keywords)
- **A position is reachable** if it's a '0' and some reachable index lies in [i - maxJump, i - minJump].
- **Maintains a running count of reachable indices in that window**, adding and removing as it slides.
- **Or BFS** that remembers the farthest index already scanned to avoid rescanning.
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** BFS that rescans every window (O(n x maxJump)); greedy farthest jump.
- **Good (3–4):** a correct search with complexity, maybe O(n x maxJump).
- **Great (5):** the sliding-window count or prefix-sum solution in O(n).

## Brute-force approach
BFS trying every jump from every index: O(n x maxJump).

## Optimal approach
Sliding window over reachable indices (or prefix sums). O(n).

## Edge cases a strong answer handles
The last index is '1' (false); minJump = maxJump; a long run of 1s.

## Leveling bands
- **Entry:** a correct but slower search.
- **Mid:** the O(n) window with hints.
- **Senior:** the O(n) solution unaided.
