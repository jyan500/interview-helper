# Reference brief — cb-target-sum: "Signs That Reach a Target"

## What this question is really testing
Can the candidate count sign assignments with a DP over reachable sums, or reduce to subset sum.

## Concept anchors (demonstrated capability, not keywords)
- **DP over sums**: a map from running total to number of ways, updated per value.
- **Or reduces**: the plus group must sum to (total + target) / 2, then count subsets.
- **Handles zeros** (each doubles the count) and impossible parity.
- **States O(n x total) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tries every assignment (2^n) without improvement; mishandles zeros.
- **Good (3–4):** a correct DP over sums.
- **Great (5):** the subset-count reduction with the parity check and zeros handled.

## Brute-force approach
Try every sign assignment: O(2^n).

## Optimal approach
Count subsets summing to (total + target) / 2. O(n x total).

## Edge cases a strong answer handles
Zeros in nums; a target larger than the total (0); odd (total + target).

## Leveling bands
- **Entry:** memoized recursion.
- **Mid:** the DP over sums unaided.
- **Senior:** the subset-sum reduction with its edge cases.
