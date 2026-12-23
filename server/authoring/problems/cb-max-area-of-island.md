# Reference brief — cb-max-area-of-island: "Largest Island"

## What this question is really testing
Can the candidate flood-fill each island once and track its size.

## Concept anchors (demonstrated capability, not keywords)
- **Flood-fills from each unvisited land cell**, counting cells.
- **Marks visited cells** so each is counted once.
- **Uses iterative DFS/BFS** to avoid deep recursion on a big island.
- **States O(rows x columns).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts islands instead of sizes; double counts cells; includes diagonals.
- **Good (3–4):** a correct flood fill with sizes.
- **Great (5):** a clean flood fill with the recursion concern and union-find mentioned.

## Brute-force approach
Union-find over land cells, then the largest set: near O(rows x columns).

## Optimal approach
Flood fill each island, keeping the largest size. O(rows x columns).

## Edge cases a strong answer handles
No land (0); all land; diagonal-only neighbors (separate islands).

## Leveling bands
- **Entry:** a correct flood fill.
- **Mid:** the flood fill unaided.
- **Senior:** all of Mid quickly.
