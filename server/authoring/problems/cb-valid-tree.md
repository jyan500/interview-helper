# Reference brief — cb-valid-tree: "Do the Edges Form a Tree"

## What this question is really testing
Can the candidate state the tree conditions (n - 1 edges and connected, or no cycle) and check them with union-find or a traversal.

## Concept anchors (demonstrated capability, not keywords)
- **Knows a tree has exactly n - 1 edges** and is connected (or acyclic).
- **Uses union-find to detect a cycle**, or DFS/BFS checking connectivity.
- **Handles undirected cycle detection correctly** (ignoring the edge back to the parent).
- **States O(n + edges)** (near-linear with union-find).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks only acyclicity or only connectivity; treats the parent edge as a cycle.
- **Good (3–4):** a correct union-find or traversal solution.
- **Great (5):** the n - 1 edge shortcut plus union-find, with both conditions explained.

## Brute-force approach
Traverse from node 0 and check that all nodes are reached and there are n - 1 edges.

## Optimal approach
Edge count check plus union-find cycle detection. Near O(n + edges).

## Edge cases a strong answer handles
n = 1 with no edges (true); disconnected forests; a single cycle.

## Leveling bands
- **Entry:** a correct traversal with help.
- **Mid:** union-find or traversal unaided.
- **Senior:** all of Mid quickly, with path compression and union by rank.
