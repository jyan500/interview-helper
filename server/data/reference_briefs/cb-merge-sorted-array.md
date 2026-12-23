# Reference brief — cb-merge-sorted-array: "Merge Into the First List"

## What this question is really testing
Can the candidate see that merging from the back avoids overwriting values it still needs.

## Concept anchors (demonstrated capability, not keywords)
- **Fills nums1 from the end**, taking the larger of the two current tails.
- **Explains why going forward would overwrite** unmerged values.
- **Stops when nums2 is used up** (the rest of nums1 is already in place).
- **States O(m + n) time and O(1) extra space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** merges forward and overwrites values; copies and sorts without noting the in-place requirement.
- **Good (3–4):** a correct back-to-front merge.
- **Great (5):** the back-to-front merge with the stopping rule and overwrite argument.

## Brute-force approach
Copy the m values out, merge forward into nums1: O(m + n) time, O(m) space; or sort: O((m + n) log).

## Optimal approach
Three pointers from the back. O(m + n) time, O(1) extra space.

## Edge cases a strong answer handles
m = 0; n = 0; all of nums2 smaller than nums1; duplicates.

## Leveling bands
- **Entry:** a correct merge, possibly with extra space.
- **Mid:** the in-place back-to-front merge.
- **Senior:** all of Mid quickly with the reasoning.
