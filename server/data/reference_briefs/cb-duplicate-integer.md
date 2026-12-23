# Reference brief — cb-duplicate-integer: "Any Repeated Value"

## What this question is really testing
Can the candidate trade space for time with a hash set, and compare it with sorting.

## Concept anchors (demonstrated capability, not keywords)
- **Uses a set to remember values seen**, returning as soon as one repeats.
- **Compares with sorting** (O(n log n), O(1) extra space if in place) and the O(n^2) pair check.
- **States O(n) time and O(n) space** for the set approach.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only the pair check, or sorts and then compares non-adjacent values.
- **Good (3–4):** a correct set or sort solution with complexity.
- **Great (5):** the set solution with the early exit and the space/time trade-off against sorting.

## Brute-force approach
Compare every pair: O(n^2).

## Optimal approach
One pass with a hash set, returning on the first repeat. O(n) time, O(n) space.

## Edge cases a strong answer handles
A single element; the repeat at the very end; negative values.

## Leveling bands
- **Entry:** a correct set or sort solution.
- **Mid:** the set solution unaided with the trade-off.
- **Senior:** all of Mid quickly, plus streaming or memory-limited variants.
