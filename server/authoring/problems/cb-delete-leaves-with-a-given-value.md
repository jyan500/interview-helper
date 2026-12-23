# Reference brief — cb-delete-leaves-with-a-given-value: "Prune Leaves With a Value"

## What this question is really testing
Can the candidate see that a post-order traversal handles the cascading deletions in one pass.

## Concept anchors (demonstrated capability, not keywords)
- **Prunes children first (post-order)**, then checks whether the node itself became a deletable leaf.
- **Returns the (possibly empty) subtree** so the parent can relink.
- **Explains why one pass suffices** (children are final before the parent is checked).
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** deletes only original leaves; repeats full passes without seeing post-order handles it.
- **Good (3–4):** a correct post-order solution.
- **Great (5):** post-order with the one-pass argument and the empty-tree case.

## Brute-force approach
Repeat passes deleting target leaves until none remain: O(n^2) worst case.

## Optimal approach
One post-order pass returning the pruned subtree. O(n) time, O(h) space.

## Edge cases a strong answer handles
The whole tree deleted; target absent; a chain of target values.

## Leveling bands
- **Entry:** a correct solution with help on the cascade.
- **Mid:** post-order unaided.
- **Senior:** all of Mid quickly.
