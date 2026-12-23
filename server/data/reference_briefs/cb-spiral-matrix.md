# Reference brief — cb-spiral-matrix: "Spiral Order of a Matrix"

## What this question is really testing
Can the candidate manage shrinking boundaries carefully, especially when the remaining rectangle is a single row or column.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps four boundaries** (top, bottom, left, right) and shrinks them after each side.
- **Guards the bottom-row and left-column passes** so a single remaining row or column isn't read twice.
- **Or simulates with a direction vector and a visited set**, turning when blocked.
- **States O(rows x columns) time**, O(1) extra space for the boundary version.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** reads some values twice or skips them on non-square matrices; infinite loops.
- **Good (3–4):** a correct boundary or simulation solution, tested on a non-square matrix.
- **Great (5):** the boundary solution with both guards explained and traced on a single row and a single column.

## Brute-force approach
Simulate the walk with a visited set, turning right when blocked: O(rows x columns) time and space.

## Optimal approach
Peel layers with four shrinking boundaries. O(rows x columns) time, O(1) extra space.

## Edge cases a strong answer handles
One row; one column; a 1 x 1 matrix; wide and tall rectangles.

## Leveling bands
- **Entry:** a correct simulation, possibly after fixing duplicates.
- **Mid:** the boundary solution unaided with guards.
- **Senior:** all of Mid, cleanly, with the guards justified.
