# Reference brief — cb-find-median-in-a-data-stream: "Median of a Number Stream"

## What this question is really testing
Can the candidate keep two heaps (a max-heap of the lower half and a min-heap of the upper half) balanced so the median is always at their tops.

## Concept anchors (demonstrated capability, not keywords)
- **Two heaps** split the numbers into lower and upper halves.
- **Rebalances** so sizes differ by at most one, with every lower value <= every upper value.
- **Median from the tops**: one top for odd counts, the average for even.
- **States O(log n) add, O(1) median.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts on every findMedian; keeps one heap; doesn't maintain the ordering between halves.
- **Good (3–4):** a correct two-heap design.
- **Great (5):** the two heaps with the invariant explained, plus follow-ups (bounded values, outliers).

## Brute-force approach
Keep a sorted list (insertion O(n)), or sort on every query.

## Optimal approach
Two heaps. O(log n) per add, O(1) per median.

## Edge cases a strong answer handles
One number; negative numbers; equal numbers; alternating extremes.

## Leveling bands
- **Entry:** a sorted-list design with a hint toward heaps.
- **Mid:** the two heaps unaided.
- **Senior:** all of Mid plus the follow-ups.
