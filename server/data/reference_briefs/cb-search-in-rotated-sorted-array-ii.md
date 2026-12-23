# Reference brief — cb-search-in-rotated-sorted-array-ii: "Search a Rotated List With Repeats"

## What this question is really testing
Can the candidate extend the rotated binary search to duplicates, and explain why the worst case becomes O(n).

## Concept anchors (demonstrated capability, not keywords)
- **Uses the sorted-half rule** from the distinct case.
- **Shrinks both ends** when nums[low], nums[middle] and nums[high] are equal and the sorted half can't be told.
- **Explains the O(n) worst case** (for example all equal values but one).
- **Average O(log n).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** applies the distinct-value search unchanged and misses cases like [1, 1, 3, 1].
- **Good (3–4):** a correct search with the equal-ends shrink.
- **Great (5):** the search with a clear explanation of why O(log n) is impossible in the worst case.

## Brute-force approach
Scan for the target: O(n).

## Optimal approach
Rotated binary search, shrinking both ends when they equal the middle. O(log n) average, O(n) worst.

## Edge cases a strong answer handles
All equal values; duplicates around the pivot; target at the pivot.

## Leveling bands
- **Entry:** a linear scan with understanding, or the search with help.
- **Mid:** the search with the equal-ends case.
- **Senior:** all of Mid with the worst-case argument.
