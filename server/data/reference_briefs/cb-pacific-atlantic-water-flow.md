# Reference brief — cb-pacific-atlantic-water-flow: "Cells Draining to Both Oceans"

## What this question is really testing
Can the candidate reverse the flow: search uphill from each ocean's edge, and intersect the two reachable sets.

## Concept anchors (demonstrated capability, not keywords)
- **Searches from the ocean edges inward**, moving to neighbors that are equal or higher.
- **Intersects the Pacific-reachable and Atlantic-reachable sets.**
- **Explains why reversing beats a search from every cell** (O(rows x columns) versus O((rows x columns)^2)).
- **Handles equal heights** (water flows between them).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** searches downhill from every cell without improvement; uses strict comparisons.
- **Good (3–4):** a correct per-cell search, or the reverse search.
- **Great (5):** the reverse search from both edges with the complexity argument.

## Brute-force approach
From every cell, search downhill to see which oceans it reaches: O((rows x columns)^2).

## Optimal approach
Two uphill searches from the ocean edges, then intersect. O(rows x columns).

## Edge cases a strong answer handles
One row or column (every cell qualifies); a flat grid; a single peak.

## Leveling bands
- **Entry:** a correct per-cell search.
- **Mid:** the reverse search with a hint.
- **Senior:** the reverse search unaided.
