# Reference brief — cb-house-robber: "Non-Adjacent Rewards"

## What this question is really testing
Can the candidate define a DP state (best total up to position i) and its transition (take i and add the best up to i - 2, or skip i), then compress it to constant space.

## Concept anchors (demonstrated capability, not keywords)
- **States the recurrence** best(i) = max(best(i-1), best(i-2) + nums[i]) and why it covers both choices.
- **Explains why greedy fails** (for example taking every other element, or always the largest).
- **Compresses to two variables** and states O(n) time, O(1) space.
- **Gets the base cases right** for one and two elements.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy choices (alternate positions, or largest first); exponential recursion with no memoization.
- **Good (3–4):** a correct DP table or memoized recursion with complexity stated.
- **Great (5):** the O(1)-space DP derived from the recurrence, with a counterexample to greedy.

## Brute-force approach
Try every valid subset: O(2^n).

## Optimal approach
DP over positions keeping the best totals with and without the previous task. O(n) time, O(1) space.

## Edge cases a strong answer handles
One task; all zeros; two large values separated by small ones.

## Leveling bands
- **Entry:** a correct DP, possibly memoized recursion after a hint.
- **Mid:** the DP unaided with complexity and base cases.
- **Senior:** all of Mid quickly, plus the circular variant (first and last adjacent) or a tree-shaped variant.
