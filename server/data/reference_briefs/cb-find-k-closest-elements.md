# Reference brief — cb-find-k-closest-elements: "K Closest Values"

## What this question is really testing
Can the candidate find the left edge of a k-wide window by binary search, or shrink from both ends.

## Concept anchors (demonstrated capability, not keywords)
- **Notices the answer is a contiguous window** of the sorted list.
- **Shrinks two pointers** from the ends (O(n)), or binary searches the window's start (O(log(n - k) + k)).
- **Applies the tie rule** (equal distance: the smaller value wins).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts by distance and forgets to re-sort; gets ties wrong.
- **Good (3–4):** the two-pointer shrink or a heap with complexity.
- **Great (5):** the binary search on the window start with the comparison explained.

## Brute-force approach
Sort by (distance, value), take k, sort again: O(n log n).

## Optimal approach
Binary search the window's left edge. O(log(n - k) + k).

## Edge cases a strong answer handles
x outside the range; duplicates; k equal to the length.

## Leveling bands
- **Entry:** a sort-based or two-pointer solution.
- **Mid:** the two-pointer shrink unaided.
- **Senior:** the binary search on the window start.
