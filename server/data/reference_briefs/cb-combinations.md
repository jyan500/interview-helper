# Reference brief — cb-combinations: "All Combinations of k Numbers"

## What this question is really testing
Can the candidate generate combinations with a start index, and prune when too few numbers remain.

## Concept anchors (demonstrated capability, not keywords)
- **Backtracking with a start index** so each combination is generated once.
- **Prunes** when the numbers left can't fill the combination.
- **States O(k x C(n, k))** for the output.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** generates permutations and de-duplicates; no start index.
- **Good (3–4):** correct backtracking.
- **Great (5):** backtracking with pruning and the output-size complexity.

## Brute-force approach
Filter all subsets of size k: O(2^n).

## Optimal approach
Backtracking with a start index and pruning. O(k x C(n, k)).

## Edge cases a strong answer handles
k = n (one combination); k = 1; n = 1.

## Leveling bands
- **Entry:** correct backtracking.
- **Mid:** backtracking with pruning.
- **Senior:** all of Mid quickly.
