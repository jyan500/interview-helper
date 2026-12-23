# Reference brief — cb-transpose-matrix: "Transpose a Matrix"

## What this question is really testing
A warm-up on 2D indexing with non-square shapes.

## Concept anchors (demonstrated capability, not keywords)
- **Allocates a columns x rows result** for non-square input.
- **Copies matrix[r][c] to result[c][r].**
- **States O(rows x columns) time and space**; knows in-place transpose only works for square matrices.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** assumes a square matrix; swaps in place on a rectangle.
- **Good (3–4):** a correct solution for any shape.
- **Great (5):** a correct solution plus the in-place square case.

## Brute-force approach
Build each result row from one input column: O(rows x columns).

## Optimal approach
Allocate the transposed shape and copy. O(rows x columns).

## Edge cases a strong answer handles
One row; one column; square matrices.

## Leveling bands
- **Entry:** a correct solution.
- **Mid:** a correct solution for rectangles.
- **Senior:** all of Mid quickly, with the in-place square variant.
