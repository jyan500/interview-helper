# Reference brief — cb-min-cost-to-connect-points: "Cheapest Way to Connect Points"

## What this question is really testing
Can the candidate recognize a minimum spanning tree on a complete graph and pick Prim's or Kruskal's with the right complexity.

## Concept anchors (demonstrated capability, not keywords)
- **Frames it as an MST** over all pairs with Manhattan weights.
- **Prim's with an O(n^2) array** suits the dense complete graph; Kruskal's needs O(n^2 log n) to sort all edges.
- **Explains why** one path between any two points means a tree.
- **States complexity** for the chosen algorithm.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy nearest-neighbor chain; connects each point to its closest point (may be disconnected).
- **Good (3–4):** a correct Kruskal's or Prim's with complexity.
- **Great (5):** Prim's O(n^2) with the dense-graph reasoning, compared with Kruskal's.

## Brute-force approach
Kruskal's over all O(n^2) edges with union-find: O(n^2 log n).

## Optimal approach
Prim's with a plain array of best distances. O(n^2) time, O(n) space.

## Edge cases a strong answer handles
One point (0); collinear points; duplicate distances.

## Leveling bands
- **Entry:** an MST with guidance.
- **Mid:** Kruskal's or Prim's unaided.
- **Senior:** Prim's O(n^2) with the trade-off explained.
