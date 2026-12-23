# Reference brief — cb-n-queens: "All Peaceful Queen Boards"

## What this question is really testing
Can the candidate backtrack row by row with O(1) conflict checks and build the board strings.

## Concept anchors (demonstrated capability, not keywords)
- **One queen per row**; tracks used columns and both diagonals (r - c, r + c).
- **Backtracks cleanly** and builds each board's strings when a placement completes.
- **Discusses complexity** (about O(n!)) and symmetry or bitmask optimizations.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks conflicts by scanning the whole board; misses a diagonal direction.
- **Good (3–4):** correct backtracking with set-based checks.
- **Great (5):** backtracking with O(1) checks and optimizations discussed.

## Brute-force approach
Try every column permutation and check diagonals: O(n! x n).

## Optimal approach
Row-by-row backtracking with column and diagonal sets. Roughly O(n!).

## Edge cases a strong answer handles
n = 1; n = 2 and 3 (no boards); n = 4.

## Leveling bands
- **Entry:** (rarely asked) backtracking with help.
- **Mid:** backtracking with diagonal sets after hints.
- **Senior:** backtracking unaided with optimizations.
