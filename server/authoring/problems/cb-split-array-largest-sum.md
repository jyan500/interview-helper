# Reference brief — cb-split-array-largest-sum: "Split Into Parts With the Smallest Largest Sum"

## What this question is really testing
Can the candidate binary search on the answer with a greedy feasibility check, or set up the interval DP, and explain why greedy packing is optimal for a fixed limit.

## Concept anchors (demonstrated capability, not keywords)
- **Defines feasibility for a limit**: greedily fill parts until the next value would exceed it, and count the parts.
- **Argues monotonicity** (a larger limit never needs more parts) and searches between max(nums) and sum(nums).
- **States O(n log(sum)) time**, versus O(k x n^2) for the DP.
- **Handles zeros and k = n.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy splitting by averages; trying all splits without bound; wrong search bounds.
- **Good (3–4):** a correct DP or binary search with complexity.
- **Great (5):** binary search on the answer with the greedy-check proof, and the DP as a comparison.

## Brute-force approach
Try every placement of k - 1 cuts: O(C(n, k - 1) x n).

## Optimal approach
Binary search the limit in [max, sum] with a greedy part count. O(n log(sum)) time, O(1) space.

## Edge cases a strong answer handles
k = 1 (the total); k = n (the maximum); zeros in nums; one very large value.

## Leveling bands
- **Entry:** (rarely asked) a DP or search with heavy guidance.
- **Mid:** binary search on the answer after a hint.
- **Senior:** binary search unaided with the greedy-feasibility argument, and the DP compared.
