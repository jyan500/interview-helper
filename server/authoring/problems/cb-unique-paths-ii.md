# Reference brief — cb-unique-paths-ii: "Paths Around Obstacles"

## What this question is really testing
Can the candidate add obstacles to the grid-paths DP, setting blocked cells to 0 and handling the first row and column.

## Concept anchors (demonstrated capability, not keywords)
- **Blocked cells contribute 0**; open cells sum from above and left.
- **Initializes correctly**: an obstacle in the first row or column blocks everything after it.
- **Handles a blocked start or end** (0).
- **One-row DP**, O(rows x columns) time, O(columns) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** initializes the first row and column to 1 regardless of obstacles.
- **Good (3–4):** a correct grid DP with obstacles.
- **Great (5):** the 1-row DP with the start, end and first-row cases traced.

## Brute-force approach
Recursively count paths: exponential.

## Optimal approach
One-row DP zeroing blocked cells. O(rows x columns).

## Edge cases a strong answer handles
Blocked start or end; an obstacle early in the first row; a fully open grid.

## Leveling bands
- **Entry:** a correct DP with help on initialization.
- **Mid:** the DP unaided.
- **Senior:** all of Mid quickly.
