# Reference brief — cb-search-2d-matrix: "Search a Sorted Matrix"

## What this question is really testing
Can the candidate treat the matrix as one sorted list and binary search it with index arithmetic.

## Concept anchors (demonstrated capability, not keywords)
- **Maps a flat index to (index // columns, index % columns).**
- **Binary searches the whole range** in O(log(rows x columns)).
- **Or searches rows, then within the row**, with the same complexity.
- **Contrasts with the staircase search** for matrices sorted only by rows and columns.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** scans everything; searches each row separately (O(rows log columns)) and calls it optimal.
- **Good (3–4):** a correct two-step or flat binary search.
- **Great (5):** the flat binary search with clean index math and the staircase contrast.

## Brute-force approach
Scan every value: O(rows x columns).

## Optimal approach
Binary search over the flattened index range. O(log(rows x columns)).

## Edge cases a strong answer handles
One row; one column; target smaller than all or larger than all.

## Leveling bands
- **Entry:** a correct binary search, maybe two-step.
- **Mid:** the flat binary search unaided.
- **Senior:** all of Mid plus the staircase variant.
