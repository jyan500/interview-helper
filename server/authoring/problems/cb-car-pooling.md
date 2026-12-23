# Reference brief — cb-car-pooling: "Car Pooling Capacity"

## What this question is really testing
Can the candidate turn intervals into boarding and leaving events (a sweep or a difference array) and apply the leave-before-board rule.

## Concept anchors (demonstrated capability, not keywords)
- **Records +passengers at from and -passengers at to**, then sweeps in order.
- **Applies 'leave before board'** at the same point (net change, or ordering drops first).
- **Uses a difference array** for small coordinates, or sorting for large ones.
- **States complexity**: O(n log n) with sorting, O(n + max coordinate) with an array.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks only pairs of overlapping trips; boards before dropping off at the same point.
- **Good (3–4):** a correct sweep or difference array.
- **Great (5):** the sweep with the tie rule explained and both implementations compared.

## Brute-force approach
Check the load at every kilometer: O(max coordinate x n).

## Optimal approach
Net change per point, swept in order. O(n log n), or O(n + 1000) with an array.

## Edge cases a strong answer handles
Back-to-back trips; one trip over capacity; many trips starting together.

## Leveling bands
- **Entry:** a correct check, maybe slower.
- **Mid:** the sweep or difference array unaided.
- **Senior:** all of Mid quickly.
