# Reference brief — cb-remove-element: "Remove a Value in Place"

## What this question is really testing
Can the candidate compact an array in place with a read pointer and a write pointer.

## Concept anchors (demonstrated capability, not keywords)
- **Uses a write index** that advances only for kept values.
- **Keeps the order** of the remaining values.
- **States O(n) time and O(1) extra space**; may mention the swap-with-end variant when order doesn't matter.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** builds a new list despite the in-place requirement; shifts the whole array on every removal (O(n^2)).
- **Good (3–4):** a correct two-pointer compaction.
- **Great (5):** the compaction plus the order-free swap variant and when it saves writes.

## Brute-force approach
Build a new list of kept values: O(n) time, O(n) space.

## Optimal approach
Read and write pointers in one pass. O(n) time, O(1) extra space.

## Edge cases a strong answer handles
Empty list; every value removed; nothing removed.

## Leveling bands
- **Entry:** a correct compaction.
- **Mid:** the two-pointer compaction unaided.
- **Senior:** all of Mid plus the variant that minimizes writes.
