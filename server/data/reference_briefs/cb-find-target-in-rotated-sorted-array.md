# Reference brief — cb-find-target-in-rotated-sorted-array: "Search a Rotated Sorted List"

## What this question is really testing
Can the candidate adapt binary search to a broken order: at every step one half is sorted, and the target's range tells which half to keep.

## Concept anchors (demonstrated capability, not keywords)
- **Identifies the sorted half** by comparing nums[low] with nums[middle].
- **Checks whether the target lies inside that sorted half's range** and moves the bounds accordingly.
- **Handles the unrotated case** and two-element ranges correctly (the <= in nums[low] <= nums[middle]).
- **States O(log n) time and O(1) space**; may alternatively find the pivot first, then search.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a linear scan; or a binary search that ignores the rotation; off-by-one on tiny ranges.
- **Good (3–4):** a correct one-pass rotated binary search or pivot-then-search, complexity stated.
- **Great (5):** the one-pass version with a clear invariant, edge cases traced, and the duplicates variant discussed.

## Brute-force approach
Scan for the target: O(n).

## Optimal approach
Binary search choosing the sorted half each step. O(log n) time, O(1) space.

## Edge cases a strong answer handles
No rotation; rotation by n - 1; target at the pivot; one or two elements.

## Leveling bands
- **Entry:** a working version, possibly pivot-then-search with help.
- **Mid:** the one-pass version unaided with edge cases.
- **Senior:** all of Mid quickly, and explains why duplicates break the O(log n) bound.
