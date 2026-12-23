# Reference brief — cb-binary-tree-right-side-view: "Tree Seen From the Right"

## What this question is really testing
Can the candidate see that 'visible from the right' means the last node of each BFS level, including left-side nodes on deeper levels.

## Concept anchors (demonstrated capability, not keywords)
- **Takes the last node of each BFS level.**
- **Or does a DFS visiting right before left**, recording the first node per depth.
- **Handles deeper left nodes** that are visible because nothing is to their right.
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only follows right children; misses left nodes on deeper levels.
- **Good (3–4):** a correct BFS or DFS solution.
- **Great (5):** both approaches with the left-node case explained.

## Brute-force approach
DFS right-first, keeping the first value per depth: O(n).

## Optimal approach
BFS by level, taking the last node. O(n) time, O(w) space.

## Edge cases a strong answer handles
Empty tree; a left-only chain; uneven depths.

## Leveling bands
- **Entry:** a correct level-order solution.
- **Mid:** BFS or DFS unaided with the left-node case.
- **Senior:** both approaches quickly.
