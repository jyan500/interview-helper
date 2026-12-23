# Reference brief — cb-count-number-of-islands: "Count the Islands"

## What this question is really testing
Can the candidate count connected components in a grid with a flood fill (DFS or BFS) or union-find, visiting each cell once.

## Concept anchors (demonstrated capability, not keywords)
- **Starts a flood fill from each unvisited land cell** and counts how many fills it starts.
- **Marks cells visited** (a set, or overwriting the grid if allowed) so no cell is processed twice.
- **Uses only the four orthogonal neighbors** with bounds checks.
- **States O(rows x columns) time** and the space of the visited set or recursion; mentions iterative BFS/DFS to avoid deep recursion on a large island.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts land cells or edges; forgets to mark visited, looping forever or double counting; includes diagonals.
- **Good (3–4):** a correct DFS or BFS flood fill with complexity stated.
- **Great (5):** a clean flood fill with the recursion-depth concern handled, plus union-find as an alternative.

## Brute-force approach
Union-find over all land cells, joining orthogonal neighbors: near O(rows x columns).

## Optimal approach
Scan the grid; on unvisited land, increment the count and flood-fill its island. O(rows x columns) time and space.

## Edge cases a strong answer handles
All water (0); all land (1); diagonal-only touching cells (separate islands); a one-row grid.

## Leveling bands
- **Entry:** a correct flood fill, maybe recursive.
- **Mid:** the flood fill unaided with complexity and the visited handling.
- **Senior:** all of Mid, plus union-find and the streaming 'add land one cell at a time' variant.
