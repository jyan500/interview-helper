# Reference brief — cb-minimum-interval-including-query: "Smallest Interval Covering Each Query"

## What this question is really testing
Can the candidate process queries offline in sorted order, adding intervals that have started to a min-heap by size and discarding those that have ended.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts intervals by left and queries by value** (remembering the original order).
- **Pushes intervals whose left <= q** into a heap keyed by size.
- **Pops intervals whose right < q** (lazy deletion), then the top is the answer.
- **States O((n + q) log n).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks every interval per query (O(n x q)); forgets to restore the query order.
- **Good (3–4):** a correct but slow solution, or the offline heap with bugs fixed.
- **Great (5):** the offline sweep with lazy deletion explained.

## Brute-force approach
For each query, scan every interval: O(n x q).

## Optimal approach
Offline sweep over sorted queries with a size-keyed min-heap. O((n + q) log n).

## Edge cases a strong answer handles
No covering interval (-1); repeated queries; nested intervals.

## Leveling bands
- **Entry:** (rarely asked) the brute force with understanding.
- **Mid:** the offline heap with hints.
- **Senior:** the offline heap unaided.
