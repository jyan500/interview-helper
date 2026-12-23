# Reference brief — cb-longest-increasing-path-in-matrix: "Longest Climbing Path in a Grid"

## What this question is really testing
Can the candidate see that strictly increasing moves form a DAG, so a DFS with memoization (or a topological order) computes every cell's best path once.

## Concept anchors (demonstrated capability, not keywords)
- **Memoizes the best path starting at each cell**, explaining why no visited set is needed (values strictly increase, so no cycles).
- **Or processes cells in sorted order / topological order** by in-degree.
- **States O(rows x columns) time** (each cell and edge once) and O(rows x columns) space.
- **Mentions recursion depth** for large grids and an iterative alternative.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** plain DFS from every cell with no memoization (exponential); a visited set that blocks valid paths.
- **Good (3–4):** memoized DFS, correct, with complexity.
- **Great (5):** memoized DFS with the DAG argument, plus the topological alternative and the recursion-depth concern.

## Brute-force approach
DFS from every cell exploring all increasing paths without memoization: exponential.

## Optimal approach
Memoized DFS (or sorting cells and relaxing from largest to smallest). O(rows x columns).

## Edge cases a strong answer handles
All equal values (1); a single cell; a strictly increasing snake through the whole grid.

## Leveling bands
- **Entry:** (rarely asked) a correct memoized DFS with help.
- **Mid:** memoized DFS with a hint, complexity stated.
- **Senior:** memoized DFS unaided with the DAG reasoning and an iterative version discussed.
