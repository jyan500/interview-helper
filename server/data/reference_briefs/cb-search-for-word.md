# Reference brief — cb-search-for-word: "Trace a Word in a Letter Grid"

## What this question is really testing
Can the candidate write a grid DFS with backtracking: mark a cell as used on the way in, unmark it on the way out, and stop early on a mismatch.

## Concept anchors (demonstrated capability, not keywords)
- **Starts a DFS from every cell matching the first letter.**
- **Marks and unmarks visited cells** (backtracking) so other paths can reuse them.
- **Prunes on mismatch** before recursing.
- **States O(rows x columns x 3^L)** time (4 directions, one is where you came from) and O(L) depth.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a visited set that is never cleared, wrongly blocking other paths; allows diagonal moves or reusing a cell.
- **Good (3–4):** a correct backtracking DFS with the complexity roughly stated.
- **Great (5):** the DFS with clean marking, early pruning, the 3^L bound, and pruning ideas (letter counts, starting from the rarer end).

## Brute-force approach
Try every sequence of distinct cells of the word's length: factorial in the number of cells.

## Optimal approach
Backtracking DFS from each matching cell, marking cells in the current path. O(R x C x 3^L) time, O(L) space.

## Edge cases a strong answer handles
A one-letter word; a word longer than the number of cells; a path that must turn back on itself (invalid); repeated letters.

## Leveling bands
- **Entry:** a working DFS, possibly needing help with unmarking.
- **Mid:** the backtracking DFS unaided with complexity.
- **Senior:** all of Mid with pruning ideas, and the multi-word variant (a trie).
