# Reference brief — cb-count-connected-components: "Count Connected Groups"

## What this question is really testing
Can the candidate count components with union-find or repeated traversal.

## Concept anchors (demonstrated capability, not keywords)
- **Union-find**: start with n groups and subtract one for every successful union.
- **Or DFS/BFS from each unvisited node**, counting starts.
- **Includes isolated nodes.**
- **States complexity** (near-linear with path compression).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts edges; forgets isolated nodes.
- **Good (3–4):** a correct union-find or traversal.
- **Great (5):** both approaches with path compression and union by rank explained.

## Brute-force approach
Traverse from every unvisited node: O(n + edges).

## Optimal approach
Union-find with path compression. Near O(n + edges).

## Edge cases a strong answer handles
No edges; a fully connected graph; isolated nodes.

## Leveling bands
- **Entry:** a correct traversal.
- **Mid:** union-find or traversal unaided.
- **Senior:** all of Mid quickly.
