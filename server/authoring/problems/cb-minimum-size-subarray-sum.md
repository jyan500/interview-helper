# Reference brief — cb-minimum-size-subarray-sum: "Shortest Subarray Reaching a Sum"

## What this question is really testing
Can the candidate use a variable sliding window, relying on all values being positive.

## Concept anchors (demonstrated capability, not keywords)
- **Grows the window to the right and shrinks from the left** while the sum still reaches target.
- **Explains why positivity matters** (shrinking only lowers the sum).
- **States O(n) time**; may mention prefix sums plus binary search for O(n log n).
- **Returns 0** when no window qualifies.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks every subarray; returns a length when nothing reaches the target.
- **Good (3–4):** the sliding window with complexity.
- **Great (5):** the window with the positivity argument and the binary-search alternative.

## Brute-force approach
Check every subarray length: O(n^2).

## Optimal approach
Sliding window. O(n) time, O(1) space.

## Edge cases a strong answer handles
No qualifying subarray (0); a single value at least target; the whole array needed.

## Leveling bands
- **Entry:** a sliding window with hints.
- **Mid:** the window unaided.
- **Senior:** all of Mid plus why negatives break it.
