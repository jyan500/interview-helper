# Reference brief — cb-combination-target-sum-ii: "Combinations Using Each Value Once"

## What this question is really testing
Can the candidate backtrack over sorted candidates, moving to the next index after a pick and skipping equal values at the same depth to avoid duplicates.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts the candidates** so duplicates are adjacent.
- **Advances to i + 1 after picking** (each position used once).
- **Skips a value equal to the previous one at the same depth**, which removes duplicate combinations without a set.
- **Prunes** when the value exceeds the remaining target.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** produces duplicate combinations; reuses a position.
- **Good (3–4):** correct backtracking, possibly de-duplicating with a set.
- **Great (5):** the same-depth skip explained clearly, with pruning.

## Brute-force approach
Every subset, de-duplicated with a set of sorted tuples: O(2^n).

## Optimal approach
Sorted backtracking with the same-depth duplicate skip. Exponential worst case, output-bound.

## Edge cases a strong answer handles
No combination; many equal values; the target equal to one value.

## Leveling bands
- **Entry:** correct backtracking with a set.
- **Mid:** the duplicate skip unaided.
- **Senior:** all of Mid with a clear explanation of why the skip works.
