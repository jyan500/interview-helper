# Reference brief — cb-binary-search: "Find in a Sorted List"

## What this question is really testing
Can the candidate write a textbook binary search with correct bounds and termination.

## Concept anchors (demonstrated capability, not keywords)
- **Maintains low and high** with a clear invariant and a matching loop condition.
- **Moves past the middle** (middle + 1 / middle - 1) so the loop always shrinks.
- **Returns -1** when the range empties.
- **States O(log n) time, O(1) space**, and avoids overflow in fixed-width languages.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a linear scan; an infinite loop from not moving past the middle.
- **Good (3–4):** a correct binary search, maybe after fixing bounds.
- **Great (5):** a clean binary search with the invariant stated and edge cases traced.

## Brute-force approach
Scan the list: O(n).

## Optimal approach
Binary search. O(log n) time, O(1) space.

## Edge cases a strong answer handles
Target at either end; a one-element list; target outside the range.

## Leveling bands
- **Entry:** a correct binary search.
- **Mid:** a correct binary search with the invariant.
- **Senior:** all of Mid quickly, plus overflow-safe midpoints and lower/upper-bound variants.
