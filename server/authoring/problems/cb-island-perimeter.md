# Reference brief — cb-island-perimeter: "Island Shoreline Length"

## What this question is really testing
Can the candidate turn a geometric description into a counting rule over a grid, without reaching for a graph traversal the problem doesn't need.

## Concept anchors (demonstrated capability, not keywords)
- **Counts exposed sides per land cell**, checking all four neighbors and treating the grid edge as water.
- **Or uses the shortcut** 4 x land - 2 x shared edges, and explains why each shared edge removes two sides.
- **Bounds-checks neighbors** correctly on every side of the grid.
- **States O(rows x columns) time and O(1) space**, and knows a DFS would work but isn't needed.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts land cells or only counts sides facing water but not the grid edge; index errors at the edges.
- **Good (3–4):** a correct neighbor-counting pass with complexity stated.
- **Great (5):** a correct pass with the 4 x land - 2 x shared insight, clean bounds handling, and a note that no traversal is needed.

## Brute-force approach
DFS or BFS from any land cell, adding 1 for every step that leaves the island or the grid: O(rows x columns).

## Optimal approach
One pass over the grid: for each land cell add 4 and subtract 2 for each land neighbor below or to the right. O(rows x columns) time, O(1) space.

## Edge cases a strong answer handles
A single land cell (4); land on the grid's edge; a one-row or one-column grid; a fully land grid.

## Leveling bands
- **Entry:** a correct neighbor-counting solution, possibly via DFS.
- **Mid:** the single-pass count unaided, with edges handled.
- **Senior:** all of Mid, with the shared-edge formula and a clear reason a traversal isn't required.
