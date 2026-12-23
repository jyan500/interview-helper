# Reference brief — cb-top-k-elements-in-list: "K Most Frequent Values"

## What this question is really testing
Can the candidate count with a hash map and select the top k in better than O(n log n), with buckets or a heap.

## Concept anchors (demonstrated capability, not keywords)
- **Counts frequencies** with a hash map.
- **Selects the top k** with a size-k min-heap (O(n log k)) or frequency buckets (O(n)).
- **Explains bucket sort by frequency** (frequencies are at most n).
- **Compares with sorting all values by count.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts the list without counting; returns the k largest values instead of most frequent.
- **Good (3–4):** a correct hash map plus heap or sort.
- **Great (5):** bucket sort by frequency in O(n), with the heap as an alternative.

## Brute-force approach
Count, then sort distinct values by count: O(n log n).

## Optimal approach
Count, then bucket by frequency. O(n).

## Edge cases a strong answer handles
k equal to the number of distinct values; one value; negative values.

## Leveling bands
- **Entry:** a correct count-and-sort.
- **Mid:** the heap or buckets unaided.
- **Senior:** buckets in O(n) with the trade-offs.
