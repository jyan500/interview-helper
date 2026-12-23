# Reference brief — cb-course-schedule-iv: "Prerequisite Queries"

## What this question is really testing
Can the candidate precompute reachability (transitive closure) once so many queries are O(1).

## Concept anchors (demonstrated capability, not keywords)
- **Precomputes reachability**: Floyd-Warshall style closure (O(n^3)) or a DFS/BFS from each node (O(n x (n + edges))).
- **Answers each query from the table** in O(1).
- **Explains why per-query search is slower** with 10^4 queries.
- **Gets the edge direction right** (a before b).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only direct prerequisites; a fresh search per query without discussing cost.
- **Good (3–4):** a correct closure or per-node traversal.
- **Great (5):** the closure with a cost comparison against per-query search.

## Brute-force approach
A DFS per query: O(queries x (n + edges)).

## Optimal approach
Transitive closure, then O(1) per query. O(n^3) or O(n x (n + edges)) precomputation.

## Edge cases a strong answer handles
No prerequisites; long chains; queries in the reverse direction.

## Leveling bands
- **Entry:** per-query search, then precomputation with a hint.
- **Mid:** precomputed reachability unaided.
- **Senior:** all of Mid with the trade-offs and topological-order alternatives.
