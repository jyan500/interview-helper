# Reference brief — cb-permutations: "All Orderings"

## What this question is really testing
Can the candidate generate permutations with backtracking, tracking which values are used (or swapping in place).

## Concept anchors (demonstrated capability, not keywords)
- **Backtracking with a used array**, or swapping values into position.
- **Undoes each choice** when returning.
- **States O(n x n!)**.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** produces duplicates or misses orderings; forgets to undo choices.
- **Good (3–4):** correct backtracking.
- **Great (5):** backtracking plus the in-place swap version.

## Brute-force approach
A library permutation generator.

## Optimal approach
Backtracking with a used array. O(n x n!).

## Edge cases a strong answer handles
One value; two values.

## Leveling bands
- **Entry:** correct backtracking with help.
- **Mid:** backtracking unaided.
- **Senior:** both versions quickly.
