# Reference brief — cb-cheapest-flight-path: "Cheapest Flight With Limited Stops"

## What this question is really testing
Can the candidate handle a shortest path with a hop limit, where plain Dijkstra is wrong without tracking stops.

## Concept anchors (demonstrated capability, not keywords)
- **Bellman-Ford for k + 1 rounds**, copying costs each round so a round adds at most one flight.
- **Or BFS by levels / Dijkstra on (city, stops)** states.
- **Explains why plain Dijkstra fails**: a cheaper route with more stops can block a valid one.
- **States O(k x flights)** for Bellman-Ford.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** plain Dijkstra ignoring the stop limit; Bellman-Ford without the per-round copy.
- **Good (3–4):** a correct bounded Bellman-Ford or state-based search.
- **Great (5):** bounded Bellman-Ford with the copy explained and the Dijkstra pitfall shown.

## Brute-force approach
Enumerate every route with at most k stops: exponential.

## Optimal approach
Bellman-Ford for k + 1 rounds with a copied cost array. O(k x E).

## Edge cases a strong answer handles
k = 0 (direct only); unreachable destination; a cheaper route needing too many stops.

## Leveling bands
- **Entry:** a working approach with hints.
- **Mid:** bounded Bellman-Ford unaided.
- **Senior:** all of Mid with the Dijkstra variant compared.
