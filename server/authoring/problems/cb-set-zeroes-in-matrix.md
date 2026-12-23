# Reference brief — cb-set-zeroes-in-matrix: "Zero Out Rows and Columns"

## What this question is really testing
Can the candidate meet O(1) space by using the first row and column as markers, handling them separately.

## Concept anchors (demonstrated capability, not keywords)
- **Records which rows and columns have a zero** (sets first, O(rows + columns) space).
- **O(1) space**: stores the markers in the first row and column, with two flags for those themselves.
- **Avoids spreading written zeros** by marking first and clearing second.
- **States O(rows x columns) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** zeros while scanning, so new zeros spread; a full copy of the matrix.
- **Good (3–4):** a correct marker-set solution.
- **Great (5):** the first-row/column marker solution with the two flags explained.

## Brute-force approach
Record zero rows and columns in sets, then clear: O(rows + columns) space.

## Optimal approach
First row and column as markers, plus two flags. O(1) extra space.

## Edge cases a strong answer handles
A zero in the first row or column; no zeros; all zeros.

## Leveling bands
- **Entry:** a correct set-based solution.
- **Mid:** the O(1)-space version with hints.
- **Senior:** the O(1)-space version unaided.
