# Reference brief — cb-maximum-product-subarray: "Largest Subarray Product"

## What this question is really testing
Can the candidate extend Kadane's idea by tracking both the largest and smallest product ending here, since a negative flips them.

## Concept anchors (demonstrated capability, not keywords)
- **Tracks max and min products ending at each index.**
- **Explains why the min matters**: a negative value turns the smallest product into the largest.
- **Handles zeros** (they reset both).
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** Kadane on products with only a max; skips negatives.
- **Good (3–4):** the max/min tracking solution.
- **Great (5):** the solution with the sign reasoning and zero handling traced.

## Brute-force approach
Every subarray's product: O(n^2).

## Optimal approach
Track max and min products ending here. O(n) time, O(1) space.

## Edge cases a strong answer handles
A single negative; zeros splitting the list; an odd number of negatives.

## Leveling bands
- **Entry:** the solution with a hint about negatives.
- **Mid:** max/min tracking unaided.
- **Senior:** all of Mid plus the prefix/suffix product alternative.
