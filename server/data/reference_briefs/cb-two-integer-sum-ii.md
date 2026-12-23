# Reference brief — cb-two-integer-sum-ii: "Pair Sum in a Sorted List"

## What this question is really testing
Can the candidate use sortedness with two pointers instead of a hash map, and argue why moving a pointer never skips the answer.

## Concept anchors (demonstrated capability, not keywords)
- **Starts pointers at both ends** and moves left up or right down depending on the sum.
- **Argues correctness**: if the sum is too small, the left value can't pair with anything to its right that is smaller than the current right.
- **Returns 1-based positions** and uses O(1) extra space.
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a hash map (ignores the O(1)-space requirement); 0-based positions.
- **Good (3–4):** two pointers with complexity.
- **Great (5):** two pointers with the correctness argument.

## Brute-force approach
Check every pair: O(n^2); or binary search per value: O(n log n).

## Optimal approach
Two pointers from the ends. O(n) time, O(1) space.

## Edge cases a strong answer handles
Negative values; the pair at the two ends; duplicates in the list.

## Leveling bands
- **Entry:** two pointers with a hint.
- **Mid:** two pointers with the argument.
- **Senior:** all of Mid quickly.
