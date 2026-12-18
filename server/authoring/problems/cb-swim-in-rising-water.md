# Reference brief — cb-swim-in-rising-water: "Crossing a Flooding Grid"

## What this question is really testing
Can the candidate recognize a minimax path problem (minimize the largest height on the route) and solve it with a modified Dijkstra, binary search plus BFS, or union-find in increasing order.

## Concept anchors (demonstrated capability, not keywords)
- **Restates the goal** as the path minimizing its maximum height, including both corners.
- **Uses Dijkstra with max instead of sum**, or binary search on t with a reachability check, or union-find adding cells in height order.
- **States complexity**: O(n^2 log n) for the heap version.
- **Explains why plain BFS by steps doesn't answer it.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** shortest path by number of steps; greedy step to the lowest neighbor; ignores the start cell's height.
- **Good (3–4):** a correct binary search plus BFS, or heap-based solution, with complexity.
- **Great (5):** the minimax Dijkstra with a correctness argument, and one alternative compared.

## Brute-force approach
Try t = 0, 1, 2, ... and test reachability with BFS each time: O(n^4).

## Optimal approach
Dijkstra where a path's cost is the max height on it. O(n^2 log n) time, O(n^2) space.

## Edge cases a strong answer handles
n = 1 (0); the target being the highest cell; a route that must go around high cells.

## Leveling bands
- **Entry:** (rarely asked) a correct reachability check with guidance.
- **Mid:** binary search plus BFS with hints.
- **Senior:** the minimax Dijkstra or union-find unaided, with alternatives compared.
