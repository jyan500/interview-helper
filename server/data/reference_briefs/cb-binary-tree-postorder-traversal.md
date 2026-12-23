# Reference brief — cb-binary-tree-postorder-traversal: "Post-Order Tree Walk"

## What this question is really testing
Can the candidate do the hardest of the three traversals iteratively: either reversing a node-right-left walk or tracking the last visited node.

## Concept anchors (demonstrated capability, not keywords)
- **Writes the recursive traversal** in left, right, node order.
- **Gives an iterative version**: reverse of node-right-left, or one stack with a last-visited pointer.
- **States O(n) time and O(h) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** wrong order; an iterative version that outputs a node before its right subtree.
- **Good (3–4):** correct recursive version and a working iterative one.
- **Great (5):** both iterative techniques explained, with their trade-offs.

## Brute-force approach
Recursive traversal: O(n) time, O(h) stack.

## Optimal approach
Iterative: collect node-right-left with a stack, then reverse. O(n) time, O(n) space.

## Edge cases a strong answer handles
Empty tree; a single node; one-sided chains.

## Leveling bands
- **Entry:** a correct recursive traversal.
- **Mid:** an iterative version.
- **Senior:** the single-stack, last-visited version and why it uses O(h) space.
