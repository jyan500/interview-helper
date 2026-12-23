# Reference brief — cb-build-a-matrix-with-conditions: "Build a Matrix From Ordering Rules"

## What this question is really testing
Can the candidate see two independent topological sorts (one for rows, one for columns) and combine them into a placement.

## Concept anchors (demonstrated capability, not keywords)
- **Topologically sorts the row conditions** to give each number a row, and separately the column conditions for a column.
- **Returns an empty list if either has a cycle.**
- **Places number v at (row position, column position)**; the rest stay 0.
- **States O(k + conditions).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tries to satisfy both kinds of conditions in one ordering; misses cycles.
- **Good (3–4):** two correct topological sorts combined.
- **Great (5):** the decomposition into independent row and column orders explained.

## Brute-force approach
Try every order of rows and columns: factorial.

## Optimal approach
Two topological sorts, then place each number. O(k + conditions).

## Edge cases a strong answer handles
A cycle in either set of conditions; duplicate conditions; k = 2.

## Leveling bands
- **Entry:** (rarely asked) the idea with help.
- **Mid:** the two sorts with a hint.
- **Senior:** the decomposition unaided.
