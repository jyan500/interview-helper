# Reference brief — cb-binary-tree-preorder-traversal: "Pre-Order Tree Walk"

## What this question is really testing
Can the candidate traverse a tree recursively and iteratively, getting the node-left-right order right.

## Concept anchors (demonstrated capability, not keywords)
- **Writes the recursive traversal** in node, left, right order.
- **Writes the iterative version** with a stack, pushing the right child before the left.
- **States O(n) time and O(h) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** wrong order; the iterative version pushes children in the wrong order.
- **Good (3–4):** correct recursive and iterative versions.
- **Great (5):** both versions, the push-order reason explained, and O(h) space discussed.

## Brute-force approach
Recursive traversal: O(n) time, O(h) stack.

## Optimal approach
Iterative traversal with an explicit stack. O(n) time, O(h) space.

## Edge cases a strong answer handles
Empty tree; a single node; one-sided chains.

## Leveling bands
- **Entry:** a correct recursive traversal.
- **Mid:** both versions.
- **Senior:** both versions plus Morris traversal.
