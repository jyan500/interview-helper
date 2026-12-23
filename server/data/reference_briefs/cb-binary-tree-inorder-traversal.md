# Reference brief — cb-binary-tree-inorder-traversal: "In-Order Tree Walk"

## What this question is really testing
Can the candidate traverse a tree recursively and, as the real test, iteratively with an explicit stack.

## Concept anchors (demonstrated capability, not keywords)
- **Writes the recursive traversal** with the left, node, right order.
- **Writes the iterative version**: push left children, pop, record, go right.
- **States O(n) time and O(h) space**, and why the iterative version helps on deep trees.
- **May mention Morris traversal** for O(1) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** visits in the wrong order; the iterative version loses nodes or loops.
- **Good (3–4):** a correct recursive traversal and an iterative attempt.
- **Great (5):** both versions correct and explained, with Morris traversal named as an option.

## Brute-force approach
Recursive traversal: O(n) time, O(h) stack.

## Optimal approach
Iterative traversal with an explicit stack. O(n) time, O(h) space.

## Edge cases a strong answer handles
Empty tree; left-only or right-only chains; a single node.

## Leveling bands
- **Entry:** a correct recursive traversal.
- **Mid:** both recursive and iterative versions.
- **Senior:** both versions plus Morris traversal and its trade-offs.
