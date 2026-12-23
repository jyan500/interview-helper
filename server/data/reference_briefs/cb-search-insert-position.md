# Reference brief — cb-search-insert-position: "Sorted Insert Position"

## What this question is really testing
Can the candidate write a correct binary search, with the right loop condition and bounds, that returns the first position whose value is at least the target.

## Concept anchors (demonstrated capability, not keywords)
- **Frames it as 'first index with value >= target'**, which covers both the found and the not-found case with one search.
- **Keeps a clear invariant** for low and high and picks a matching loop condition (low < high with high = n, or low <= high with high = n - 1).
- **Handles both ends:** target below every value (0) and above every value (n).
- **States O(log n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a linear scan despite the O(log n) requirement, or a binary search that loops forever or is off by one at the ends.
- **Good (3–4):** a correct binary search with minor fumbling on bounds, fixed while tracing an example.
- **Great (5):** a clean binary search with a stated invariant, both ends handled, and the examples traced.

## Brute-force approach
Scan from the left for the first value >= target: O(n).

## Optimal approach
Binary search for the first index whose value is >= target (lower bound). O(log n) time, O(1) space.

## Edge cases a strong answer handles
Target smaller than all values (0); larger than all (n); a one-element list; target equal to the first or last value.

## Leveling bands
- **Entry:** a working binary search, possibly with help on the bounds.
- **Mid:** a correct binary search unaided, with both ends handled.
- **Senior:** all of Mid, with the invariant explained and the lower-bound idea named as reusable.
