# Reference brief — cb-invert-a-binary-tree: "Mirror a Binary Tree"

## What this question is really testing
Can the candidate apply one operation to every node with a recursive or iterative traversal.

## Concept anchors (demonstrated capability, not keywords)
- **Swaps the children of every node**, recursively or with a stack or queue.
- **Returns the root** (the same node, now mirrored).
- **States O(n) time and O(h) space** (O(w) for BFS).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** swaps only the root's children; creates a new tree but loses values.
- **Good (3–4):** a correct recursive or iterative solution with complexity.
- **Great (5):** both versions and their space costs.

## Brute-force approach
Recursively build a mirrored copy: O(n) time and space.

## Optimal approach
Swap children in place during any traversal. O(n) time, O(h) space.

## Edge cases a strong answer handles
Empty tree; a single node; one-sided chains.

## Leveling bands
- **Entry:** a correct recursive solution.
- **Mid:** recursive and iterative versions.
- **Senior:** all of Mid quickly.
