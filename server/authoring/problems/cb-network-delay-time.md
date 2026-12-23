# Reference brief — cb-network-delay-time: "Signal Spread Time"

## What this question is really testing
Can the candidate recognize single-source shortest paths with non-negative weights and implement Dijkstra correctly, then read the answer as the largest shortest distance.

## Concept anchors (demonstrated capability, not keywords)
- **Maps it to shortest paths**: each node's receive time is its shortest distance from k, and the answer is the maximum.
- **Implements Dijkstra with a priority queue**, skipping stale entries.
- **Detects unreachable nodes** and returns -1.
- **States O(E log V) time**, and can compare with BFS (only for equal weights) and Bellman-Ford.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** plain BFS that ignores weights; returns the sum of all weights; misses unreachable nodes.
- **Good (3–4):** a correct Dijkstra with complexity stated.
- **Great (5):** Dijkstra with stale-entry handling, the -1 case, and why BFS or DFS alone would be wrong.

## Brute-force approach
Bellman-Ford: relax every link n - 1 times. O(V x E).

## Optimal approach
Dijkstra from k with a min-heap; answer is the largest distance if all n nodes are reached. O(E log V) time, O(V + E) space.

## Edge cases a strong answer handles
Unreachable nodes (-1); zero-weight links; n = 1 (0); multiple routes where the longer hop count is faster.

## Leveling bands
- **Entry:** reaches Dijkstra with hints, or a correct Bellman-Ford.
- **Mid:** Dijkstra unaided with the -1 case.
- **Senior:** all of Mid, discussing negative weights, dense graphs, and heap versus array implementations.
