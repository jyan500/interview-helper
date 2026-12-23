# Reference brief — cb-kth-largest-element-in-an-array: "K-th Largest Value"

## What this question is really testing
Can the candidate go beyond sorting: a size-k min-heap, or quickselect with average O(n).

## Concept anchors (demonstrated capability, not keywords)
- **Size-k min-heap**: O(n log k).
- **Quickselect**: partition around a pivot and recurse into one side, average O(n), worst O(n^2) (randomized pivots).
- **Counts duplicates separately.**
- **Compares the approaches** (memory, worst case, streaming).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts and stops there without discussion; a max-heap of everything without justification.
- **Good (3–4):** the size-k heap with complexity.
- **Great (5):** quickselect implemented correctly with the pivot discussion, plus the heap.

## Brute-force approach
Sort and index: O(n log n).

## Optimal approach
Quickselect, average O(n); or a size-k min-heap, O(n log k).

## Edge cases a strong answer handles
k = 1; k = n; many duplicates; negative values.

## Leveling bands
- **Entry:** sorting, then the heap with a hint.
- **Mid:** the heap unaided, quickselect discussed.
- **Senior:** quickselect unaided with the worst-case discussion.
