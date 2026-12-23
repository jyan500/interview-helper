# Reference brief — cb-partition-to-k-equal-sum-subsets: "Split Into K Equal-Sum Groups"

## What this question is really testing
Can the candidate write a pruned backtracking search (or bitmask DP) for a partition problem.

## Concept anchors (demonstrated capability, not keywords)
- **Checks divisibility** and that no value exceeds the group target.
- **Places values largest first**, backtracking on overflow.
- **Prunes**: skip groups with the same current sum, stop when a value fails in an empty group.
- **Mentions bitmask DP** (O(2^n x n)).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy filling; ignores that every value must be used; no pruning.
- **Good (3–4):** correct backtracking with the divisibility check.
- **Great (5):** backtracking with strong pruning, plus the bitmask DP alternative.

## Brute-force approach
Assign every value to one of k groups in all ways: O(k^n).

## Optimal approach
Backtracking with sorting and symmetry pruning, or bitmask DP over subsets. O(2^n x n) for the DP.

## Edge cases a strong answer handles
k = 1; a value larger than the target; all equal values.

## Leveling bands
- **Entry:** correct backtracking with help.
- **Mid:** backtracking with pruning.
- **Senior:** all of Mid plus the bitmask DP.
