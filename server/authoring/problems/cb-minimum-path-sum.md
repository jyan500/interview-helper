# Reference brief — cb-minimum-path-sum: "Cheapest Path Through a Grid"

## What this question is really testing
Can the candidate write the grid DP for a minimum (cell value + min of above and left) with correct edges.

## Concept anchors (demonstrated capability, not keywords)
- **dp[r][c] = grid[r][c] + min(dp[r-1][c], dp[r][c-1])**, with the first row and column as running sums.
- **Reduces to one row** or updates the grid in place (if allowed).
- **States O(rows x columns) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy cheapest next step; ignores the edge rows.
- **Good (3–4):** a correct grid DP.
- **Great (5):** the 1-row DP with edges handled.

## Brute-force approach
Recursively try both moves from every cell: exponential.

## Optimal approach
Grid DP in one row. O(rows x columns) time, O(columns) space.

## Edge cases a strong answer handles
One row or column; zeros; a single cell.

## Leveling bands
- **Entry:** a correct DP.
- **Mid:** the DP unaided.
- **Senior:** all of Mid quickly.
