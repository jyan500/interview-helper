# Reference brief — cb-last-stone-weight-ii: "Smallest Final Stone"

## What this question is really testing
Can the candidate see that any smash sequence splits the stones into two signed groups, reducing the problem to the most balanced partition (subset sum).

## Concept anchors (demonstrated capability, not keywords)
- **Reframes**: the final weight is |sum(A) - sum(B)| for some split of the stones into two groups.
- **Subset-sum DP** for the largest sum not exceeding total / 2.
- **States O(n x total) time.**
- **Contrasts with Last Stone Weight**, where the heaviest-first rule is fixed.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedily smashes the heaviest pair; tries every sequence.
- **Good (3–4):** the subset-sum reduction with a correct DP.
- **Great (5):** the reduction explained (why any split is achievable) plus the DP.

## Brute-force approach
Search every sequence of smashes: exponential.

## Optimal approach
Subset-sum DP up to total / 2; answer total - 2 x best. O(n x total).

## Edge cases a strong answer handles
One stone; two equal stones (0); all equal stones.

## Leveling bands
- **Entry:** the reduction with heavy hints.
- **Mid:** the reduction and DP with a hint.
- **Senior:** the reduction unaided with its justification.
