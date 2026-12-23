# Reference brief — cb-kth-smallest-integer-in-bst: "K-th Smallest in a Search Tree"

## What this question is really testing
Can the candidate use in-order traversal of a BST and stop early at the k-th value.

## Concept anchors (demonstrated capability, not keywords)
- **In-order traversal visits values in sorted order.**
- **Stops after k values** (iterative stack makes this easy).
- **States O(h + k) time.**
- **Discusses the follow-up**: with frequent queries and updates, store subtree sizes.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** collects all values and sorts (ignores the BST property) without discussion.
- **Good (3–4):** a correct in-order traversal with an early stop.
- **Great (5):** the iterative early-stop traversal plus the subtree-size follow-up.

## Brute-force approach
Collect all values and sort: O(n log n).

## Optimal approach
Iterative in-order traversal, stopping at the k-th value. O(h + k) time, O(h) space.

## Edge cases a strong answer handles
k = 1; k = n; a skewed tree.

## Leveling bands
- **Entry:** an in-order traversal.
- **Mid:** the traversal with an early stop.
- **Senior:** all of Mid plus the augmented-tree follow-up.
