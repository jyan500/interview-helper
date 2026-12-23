# Reference brief — cb-sum-of-all-subset-xor-totals: "Sum of Subset XOR Totals"

## What this question is really testing
Can the candidate enumerate subsets with backtracking or bitmasks, and, as a stretch, find the closed form.

## Concept anchors (demonstrated capability, not keywords)
- **Enumerates all 2^n subsets** with backtracking or a bitmask loop.
- **Computes each XOR incrementally** during backtracking instead of from scratch.
- **Finds the O(n) formula**: a bit set in any value is set in exactly half of the subsets, so the answer is (OR of all values) x 2^(n-1).
- **States complexity** for each approach.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only counts non-empty subsets wrongly, or sums values instead of XOR.
- **Good (3–4):** a correct 2^n enumeration with complexity.
- **Great (5):** the enumeration plus the bitwise-OR formula with its argument.

## Brute-force approach
Enumerate every subset and XOR its values: O(n x 2^n).

## Optimal approach
OR of all values times 2^(n-1). O(n).

## Edge cases a strong answer handles
One element; repeated values; all equal values.

## Leveling bands
- **Entry:** a correct enumeration.
- **Mid:** backtracking with incremental XOR.
- **Senior:** the closed form with a clear proof.
