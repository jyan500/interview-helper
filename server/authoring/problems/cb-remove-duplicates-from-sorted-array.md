# Reference brief — cb-remove-duplicates-from-sorted-array: "Remove Repeats From a Sorted List"

## What this question is really testing
Can the candidate use the sorted order to compact distinct values with two pointers.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a write index** and copies a value only when it differs from the last written one.
- **Uses sortedness** (equal values are adjacent), so no set is needed.
- **States O(n) time and O(1) extra space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** uses a set and loses the in-place requirement; compares with the wrong neighbor.
- **Good (3–4):** a correct two-pointer compaction.
- **Great (5):** the compaction, the sortedness argument, and the 'at most twice' variant.

## Brute-force approach
Collect distinct values with a set: O(n) space.

## Optimal approach
Read and write pointers comparing with the last written value. O(n) time, O(1) space.

## Edge cases a strong answer handles
All equal; all distinct; a single element.

## Leveling bands
- **Entry:** a correct compaction.
- **Mid:** the compaction unaided.
- **Senior:** all of Mid plus the generalization to keeping at most k copies.
