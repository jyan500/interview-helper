# Reference brief — cb-path-with-minimum-effort: "Least-Effort Route"

## What this question is really testing
Can the candidate recognize a minimax path and adapt Dijkstra (max instead of sum), or binary search the effort with BFS.

## Concept anchors (demonstrated capability, not keywords)
- **Restates effort as the largest step on the route** and the goal as minimizing it.
- **Dijkstra with max**: a cell's cost is the max of the path cost so far and the step into it.
- **Or binary search the effort** with a reachability check, or union-find over sorted edges.
- **States O(rows x columns x log(rows x columns))** for Dijkstra.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** plain BFS by steps; greedy lowest neighbor; sums differences.
- **Good (3–4):** a correct binary search plus BFS, or modified Dijkstra.
- **Great (5):** modified Dijkstra with the stale-entry check, and one alternative compared.

## Brute-force approach
Try each effort limit from 0 up with a reachability search.

## Optimal approach
Dijkstra keyed by the largest step so far. O(RC log(RC)).

## Edge cases a strong answer handles
A single cell (0); one row; equal heights everywhere.

## Leveling bands
- **Entry:** a working approach with hints.
- **Mid:** modified Dijkstra or binary search unaided.
- **Senior:** all of Mid with the alternatives compared.
