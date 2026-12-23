# Reference brief — cb-k-closest-points-to-origin: "K Points Closest to the Origin"

## What this question is really testing
Can the candidate pick the k smallest by distance with a heap or quickselect, using squared distances.

## Concept anchors (demonstrated capability, not keywords)
- **Compares squared distances** (no square roots needed).
- **Size-k max-heap**: O(n log k); or quickselect: average O(n).
- **States the trade-offs** and that any order is fine.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts by x or y only; takes square roots and compares floats carelessly.
- **Good (3–4):** sort by squared distance, or a heap.
- **Great (5):** a heap or quickselect with the trade-offs explained.

## Brute-force approach
Sort all points by squared distance: O(n log n).

## Optimal approach
Size-k max-heap (O(n log k)) or quickselect (average O(n)).

## Edge cases a strong answer handles
k = n; points on the axes; negative coordinates.

## Leveling bands
- **Entry:** a correct sort-based solution.
- **Mid:** the heap solution unaided.
- **Senior:** quickselect with the worst-case discussion.
