# Reference brief — cb-binary-tree-diameter: "Longest Path in a Binary Tree"

## What this question is really testing
Can the candidate compute a global answer from a post-order traversal: each node returns its height while updating the best path that bends at it.

## Concept anchors (demonstrated capability, not keywords)
- **Sees that the longest path bends at some node** and equals that node's left height plus right height.
- **Returns height while updating a running maximum**, so each node is visited once.
- **Counts edges, not nodes**, consistently.
- **States O(n) time and O(h) space**, and notes recursion depth on a long chain.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns left height + right height at the root only; counts nodes instead of edges.
- **Good (3–4):** a correct post-order solution with complexity, possibly after fixing an off-by-one.
- **Great (5):** the one-pass height-and-maximum solution explained clearly, with the edge-counting convention and deep-tree stack depth discussed.

## Brute-force approach
For every node, compute both subtree heights separately: O(n^2) worst case.

## Optimal approach
Post-order DFS returning height and updating the best left + right sum. O(n) time, O(h) space.

## Edge cases a strong answer handles
A single node (0); a chain (n - 1); the longest path entirely inside one subtree.

## Leveling bands
- **Entry:** a correct solution, possibly the O(n^2) version with clear reasoning.
- **Mid:** the O(n) post-order solution unaided.
- **Senior:** all of Mid quickly, and can generalize (weighted edges, n-ary trees, returning the path itself).
