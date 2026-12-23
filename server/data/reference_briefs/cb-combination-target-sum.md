# Reference brief — cb-combination-target-sum: "Combinations Reaching a Target"

## What this question is really testing
Can the candidate write a backtracking search that generates each combination exactly once, by only choosing candidates at or after the current index, and prune early.

## Concept anchors (demonstrated capability, not keywords)
- **Avoids duplicate orderings** by passing a start index (reuse allowed, so the index doesn't advance after a pick).
- **Prunes** when the remaining target goes negative, or breaks early on sorted candidates.
- **Copies the path** when recording a combination.
- **Can discuss complexity** in terms of the output size and the target / smallest candidate depth.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** generates permutations and de-duplicates afterwards with sets; forgets to copy the path; infinite recursion on reuse.
- **Good (3–4):** correct backtracking with a start index, explained.
- **Great (5):** backtracking with sorting and early break, a clear complexity discussion, and contrast with the no-reuse variant.

## Brute-force approach
Enumerate every multiset of candidates up to target / min(candidates) items and keep those that sum to target.

## Optimal approach
DFS with a start index and a remaining target; record when it reaches 0, stop when it would go negative. Exponential in the worst case, bounded by the output size times depth.

## Edge cases a strong answer handles
No combination (empty list); target equal to a candidate; a candidate larger than the target.

## Leveling bands
- **Entry:** correct backtracking, possibly with de-duplication help.
- **Mid:** backtracking with a start index unaided.
- **Senior:** all of Mid, with pruning and the variants (each number once, or duplicates in the input).
