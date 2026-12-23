# Reference brief — cb-islands-and-treasure: "Distance to the Nearest Gate"

## What this question is really testing
Can the candidate use multi-source BFS from all gates at once so each room gets its nearest distance in one pass.

## Concept anchors (demonstrated capability, not keywords)
- **Starts BFS from every gate simultaneously.**
- **Writes each room's distance the first time BFS reaches it** (which is the shortest).
- **Leaves unreachable rooms untouched** and never passes through walls.
- **States O(rows x columns).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** BFS from each room separately (O((rows x columns)^2)); DFS that writes non-shortest distances.
- **Good (3–4):** a correct multi-source BFS.
- **Great (5):** multi-source BFS with the reason first-visit is shortest.

## Brute-force approach
BFS from every room to its nearest gate: O((rows x columns)^2).

## Optimal approach
Multi-source BFS from all gates. O(rows x columns).

## Edge cases a strong answer handles
No gates; rooms walled off; a grid of only gates.

## Leveling bands
- **Entry:** a correct BFS, maybe per room.
- **Mid:** multi-source BFS unaided.
- **Senior:** all of Mid quickly.
