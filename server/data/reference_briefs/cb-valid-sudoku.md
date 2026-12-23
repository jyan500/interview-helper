# Reference brief — cb-valid-sudoku: "Check a Partial Sudoku"

## What this question is really testing
Can the candidate check three kinds of groups in one pass with sets, getting the box index right.

## Concept anchors (demonstrated capability, not keywords)
- **Tracks seen digits per row, column and box** with sets (or one set of tagged keys).
- **Computes the box index** as (r // 3, c // 3) or 3 * (r // 3) + c // 3.
- **Skips empty cells** and doesn't try to solve the puzzle.
- **States O(81) = O(1) time**, or O(n^2) for an n by n board.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks rows only; wrong box index; tries to solve the board.
- **Good (3–4):** a correct one- or three-pass set solution.
- **Great (5):** a single pass with clean box indexing and the generalization to n by n.

## Brute-force approach
Collect every row, column and box and check each for repeats.

## Optimal approach
One pass with sets keyed by row, column and box. O(1) for a 9 by 9 board.

## Edge cases a strong answer handles
An empty board; a duplicate only within a box; a duplicate in a column.

## Leveling bands
- **Entry:** a correct check of all three group kinds.
- **Mid:** a single pass with the box index explained.
- **Senior:** all of Mid quickly, plus bitmasks instead of sets.
