# Reference brief — cb-count-paths: "Paths Through a Grid"

## What this question is really testing
Can the candidate set up a grid DP (paths to a cell = paths from above + paths from the left), and see the combinatorial formula.

## Concept anchors (demonstrated capability, not keywords)
- **dp[r][c] = dp[r-1][c] + dp[r][c-1]**, with the first row and column all 1.
- **Reduces to one row** of O(n) space.
- **Knows the formula** C(m + n - 2, m - 1) and why (choosing which moves are down).
- **States O(m x n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** exponential recursion without memoization.
- **Good (3–4):** a correct grid DP.
- **Great (5):** the 1-row DP plus the combinatorial formula with its reasoning.

## Brute-force approach
Recursively count paths from each cell: exponential.

## Optimal approach
One-row DP: O(m x n) time, O(n) space; or the binomial coefficient.

## Edge cases a strong answer handles
A single row or column (1); a 1 by 1 grid (1).

## Leveling bands
- **Entry:** a correct DP.
- **Mid:** the 1-row DP unaided.
- **Senior:** all of Mid plus the formula.
