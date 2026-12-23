# Reference brief — cb-sort-an-array: "Sort a List Yourself"

## What this question is really testing
Can the candidate implement an O(n log n) sort correctly and discuss the trade-offs between merge sort, heap sort and quicksort.

## Concept anchors (demonstrated capability, not keywords)
- **Implements merge sort, heap sort or quicksort** correctly.
- **Knows the trade-offs**: merge sort is stable with O(n) extra space; heap sort is in place, not stable; quicksort averages O(n log n) but needs random pivots to avoid O(n^2).
- **Handles duplicates and negatives.**
- **Mentions counting sort** for the bounded value range.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** an O(n^2) sort (bubble, insertion) presented as fine; quicksort with a fixed pivot and no discussion.
- **Good (3–4):** a correct O(n log n) sort with complexity.
- **Great (5):** a correct sort with the trade-offs explained and counting sort noted.

## Brute-force approach
Insertion sort: O(n^2).

## Optimal approach
Merge sort (or heap sort). O(n log n) time.

## Edge cases a strong answer handles
All equal values; already sorted; reverse sorted.

## Leveling bands
- **Entry:** a correct O(n log n) sort with help.
- **Mid:** a correct sort with trade-offs.
- **Senior:** all of Mid plus counting or radix sort for bounded values.
