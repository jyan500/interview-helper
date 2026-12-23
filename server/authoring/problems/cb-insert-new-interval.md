# Reference brief — cb-insert-new-interval: "Insert an Interval"

## What this question is really testing
Can the candidate use the sorted input to insert in one pass: copy the intervals before, merge the overlapping ones, copy the rest.

## Concept anchors (demonstrated capability, not keywords)
- **Three phases**: intervals ending before the new one; overlapping intervals merged into it; the rest.
- **Applies the touching rule** (end >= start merges).
- **States O(n) time**, versus O(n log n) if re-sorting and merging.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** re-sorts and merges without using the sorted input; misses touching intervals.
- **Good (3–4):** a correct one-pass insert, or sort-and-merge with complexity.
- **Great (5):** the three-phase one pass with the boundary rule traced.

## Brute-force approach
Append and run a full merge: O(n log n).

## Optimal approach
One pass in three phases. O(n) time.

## Edge cases a strong answer handles
Empty list; new interval before all or after all; covering every interval; touching endpoints.

## Leveling bands
- **Entry:** a correct sort-and-merge.
- **Mid:** the one-pass insert unaided.
- **Senior:** all of Mid quickly, plus a binary search for the insertion point.
