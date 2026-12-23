# Reference brief — cb-median-of-two-sorted-arrays: "Median of Two Sorted Lists"

## What this question is really testing
Can the candidate binary search a partition of the shorter list so that the left halves together hold the smaller half of all values.

## Concept anchors (demonstrated capability, not keywords)
- **Searches the cut position in the shorter list**; the other cut follows from the half size.
- **Checks the cross conditions** (left max of each <= right min of the other) and moves the cut.
- **Handles empty sides** with infinities, and odd versus even totals.
- **States O(log min(m, n)).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** merges both lists (O(m + n)) and presents it as meeting the requirement; off-by-one in the partition.
- **Good (3–4):** the O(m + n) merge, or the partition search with bugs fixed.
- **Great (5):** the partition search with the invariant explained and edge cases traced.

## Brute-force approach
Merge the lists until the middle: O(m + n).

## Optimal approach
Binary search the partition of the shorter list. O(log min(m, n)).

## Edge cases a strong answer handles
One list empty; all of one list smaller; duplicates across lists; even and odd totals.

## Leveling bands
- **Entry:** the merge approach with understanding of the target.
- **Mid:** the partition search with heavy hints.
- **Senior:** the partition search unaided.
