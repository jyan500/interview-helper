# Reference brief — cb-level-order-traversal-of-binary-tree: "Tree Values by Level"

## What this question is really testing
Can the candidate do a breadth-first traversal and separate the levels, either by processing the queue one level at a time or by tracking depth.

## Concept anchors (demonstrated capability, not keywords)
- **Uses a queue** and processes exactly the current level's size each round.
- **Or uses DFS with a depth index** and explains it still yields left-to-right order.
- **Handles the empty tree.**
- **States O(n) time and O(width) space** for BFS.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a DFS that mixes levels; a single flat list; mishandles null children.
- **Good (3–4):** a correct level-by-level BFS with complexity.
- **Great (5):** BFS with the level-size loop, the DFS alternative, and the space bound by tree width.

## Brute-force approach
DFS with a depth parameter, appending to the list for that depth: O(n).

## Optimal approach
BFS with a queue, one level per iteration. O(n) time, O(w) space for width w.

## Edge cases a strong answer handles
Empty tree; a single node; a skewed tree (one node per level).

## Leveling bands
- **Entry:** a correct BFS, maybe with help separating levels.
- **Mid:** BFS unaided with levels separated.
- **Senior:** all of Mid quickly, plus variants (zigzag order, right side view).
