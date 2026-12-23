# Reference brief — cb-evaluate-division: "Evaluate Division Queries"

## What this question is really testing
Can the candidate model ratios as a weighted graph (a / b = v gives edges a->b with v and b->a with 1/v) and answer queries by multiplying along a path.

## Concept anchors (demonstrated capability, not keywords)
- **Builds the weighted graph** with both directions.
- **Answers each query with BFS/DFS**, multiplying weights along the path.
- **Handles unknown variables** (-1.0) and x / x for known x (1.0).
- **Mentions weighted union-find** or precomputed closure for many queries.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only direct equations; treats unknown x / x as 1.0; loses the inverse edges.
- **Good (3–4):** a correct graph search per query.
- **Great (5):** the graph search plus weighted union-find, with the edge cases right.

## Brute-force approach
Floyd-Warshall-style closure of all known ratios: O(V^3).

## Optimal approach
Weighted graph with BFS per query: O(queries x (V + E)); or weighted union-find.

## Edge cases a strong answer handles
Unknown variables; x / x; disconnected groups of variables.

## Leveling bands
- **Entry:** a correct search with help building the graph.
- **Mid:** the graph search unaided.
- **Senior:** all of Mid plus weighted union-find.
