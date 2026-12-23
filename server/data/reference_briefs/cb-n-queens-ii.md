# Reference brief — cb-n-queens-ii: "Count Peaceful Queen Placements"

## What this question is really testing
Can the candidate write a backtracking search with constant-time conflict checks, placing one queen per row.

## Concept anchors (demonstrated capability, not keywords)
- **Places one queen per row**, which removes row conflicts by construction.
- **Tracks used columns and both diagonals** (row - column and row + column) in sets or arrays for O(1) checks.
- **Backtracks cleanly**, undoing each placement.
- **Discusses complexity** (roughly O(n!)) and optimizations (bitmasks, symmetry).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tries every arrangement of n queens on n^2 squares; checks conflicts by scanning the whole board; misses one diagonal direction.
- **Good (3–4):** correct row-by-row backtracking with set-based checks.
- **Great (5):** backtracking with O(1) checks, a clear complexity discussion, and bitmask or symmetry ideas.

## Brute-force approach
Try every permutation of columns and check the diagonals: O(n! x n).

## Optimal approach
Row-by-row backtracking with column and diagonal sets. Roughly O(n!) time, O(n) space.

## Edge cases a strong answer handles
n = 1 (1); n = 2 and 3 (0); larger n where pruning matters.

## Leveling bands
- **Entry:** (rarely asked) correct backtracking with help on diagonals.
- **Mid:** backtracking with diagonal sets after hints.
- **Senior:** the backtracking unaided with O(1) checks and optimizations discussed.
