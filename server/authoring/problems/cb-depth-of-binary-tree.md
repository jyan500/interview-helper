# Reference brief — cb-depth-of-binary-tree: "Depth of a Binary Tree"

## What this question is really testing
Can the candidate express a tree property recursively, and also compute it with BFS levels.

## Concept anchors (demonstrated capability, not keywords)
- **Recursive definition**: 1 + max(depth(left), depth(right)), with 0 for an empty tree.
- **Or counts BFS levels.**
- **States O(n) time** and the recursion-depth concern on a 10^4-node chain.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts edges instead of nodes; adds both subtree depths.
- **Good (3–4):** a correct recursive or BFS solution with complexity.
- **Great (5):** both versions, with the deep-chain stack issue handled.

## Brute-force approach
Recursion: O(n) time, O(h) stack.

## Optimal approach
BFS counting levels (or recursion). O(n) time.

## Edge cases a strong answer handles
Empty tree (0); a single node (1); a long chain.

## Leveling bands
- **Entry:** a correct recursive solution.
- **Mid:** recursive and BFS versions.
- **Senior:** all of Mid quickly, with the stack-depth concern.
