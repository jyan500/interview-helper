# Reference brief — cb-open-the-lock: "Open a Combination Lock"

## What this question is really testing
Can the candidate model combinations as graph nodes with 8 neighbors each and run BFS with dead ends removed.

## Concept anchors (demonstrated capability, not keywords)
- **BFS from '0000'** over combinations, 8 neighbors each (4 wheels x up/down) with wraparound.
- **Treats dead ends as removed nodes**, including the start.
- **Marks visited when enqueued.**
- **States O(10^4 x 8)** and mentions bidirectional BFS.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** DFS for shortest path; forgets wraparound; doesn't check '0000'.
- **Good (3–4):** a correct BFS.
- **Great (5):** BFS with the edge cases and a bidirectional variant discussed.

## Brute-force approach
BFS level by level over all combinations.

## Optimal approach
BFS from '0000' skipping dead ends. O(10^4) states.

## Edge cases a strong answer handles
'0000' as a dead end; target '0000' (0 moves); targets needing wraparound.

## Leveling bands
- **Entry:** a correct BFS with help modeling the graph.
- **Mid:** BFS unaided.
- **Senior:** all of Mid plus bidirectional BFS.
