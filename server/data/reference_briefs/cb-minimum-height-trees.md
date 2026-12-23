# Reference brief — cb-minimum-height-trees: "Roots of Minimum Height"

## What this question is really testing
Can the candidate find a tree's center by peeling leaves layer by layer (topological trimming).

## Concept anchors (demonstrated capability, not keywords)
- **Removes all current leaves repeatedly** until one or two nodes remain.
- **Explains why** the remaining nodes are the centers of the longest path.
- **Knows there are at most two answers.**
- **States O(n) time**, versus O(n^2) for a BFS from every node.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** BFS from every node without improvement; returns one node when there are two centers.
- **Good (3–4):** the per-node BFS, correct, or trimming with bugs fixed.
- **Great (5):** leaf trimming with the center argument.

## Brute-force approach
BFS height from every node: O(n^2).

## Optimal approach
Trim leaves layer by layer. O(n).

## Edge cases a strong answer handles
n = 1 or 2; a star; a path with even or odd length.

## Leveling bands
- **Entry:** a correct per-node BFS.
- **Mid:** leaf trimming with a hint.
- **Senior:** leaf trimming unaided with the reasoning.
