# Reference brief — cb-surrounded-regions: "Capture Surrounded Regions"

## What this question is really testing
Can the candidate invert the problem: mark everything reachable from the edge as safe, then flip the rest.

## Concept anchors (demonstrated capability, not keywords)
- **Flood-fills from edge 'O' cells** to mark safe regions.
- **Flips every unmarked 'O'.**
- **Explains why starting from the edge is simpler** than testing each region.
- **States O(rows x columns).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** flips any 'O' with 'X' neighbors; misses regions that reach the edge through a path.
- **Good (3–4):** a correct region-by-region or edge flood fill.
- **Great (5):** the edge-first flood fill with the reasoning.

## Brute-force approach
Flood-fill each region and flip it if none of its cells is on the edge: O(rows x columns).

## Optimal approach
Flood fill from edge 'O' cells, then flip the unmarked ones. O(rows x columns).

## Edge cases a strong answer handles
All 'O'; all 'X'; a one-row board; a region touching the edge only at a corner.

## Leveling bands
- **Entry:** a correct flood fill.
- **Mid:** the edge-first approach unaided.
- **Senior:** all of Mid quickly, plus union-find as an alternative.
