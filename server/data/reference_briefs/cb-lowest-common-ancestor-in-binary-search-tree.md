# Reference brief — cb-lowest-common-ancestor-in-binary-search-tree: "Lowest Common Ancestor in a Search Tree"

## What this question is really testing
Can the candidate use the BST ordering to walk down from the root until p and q split, instead of a general-tree LCA.

## Concept anchors (demonstrated capability, not keywords)
- **Walks down**: both smaller, go left; both larger, go right; otherwise this node is the answer.
- **Explains why the split point is the LCA.**
- **Handles one value being the ancestor of the other.**
- **States O(h) time and O(1) space** iteratively.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** ignores the BST property and searches the whole tree without saying why; misses the ancestor case.
- **Good (3–4):** the BST walk, recursive or iterative, with complexity.
- **Great (5):** the iterative O(1)-space walk with the reasoning, and the general binary-tree LCA contrasted.

## Brute-force approach
Record the root-to-node paths of p and q and find the last shared node: O(n).

## Optimal approach
Walk from the root, following both values while they're on the same side. O(h) time, O(1) space.

## Edge cases a strong answer handles
One value is the other's ancestor; both values on the same deep branch; the root as the answer.

## Leveling bands
- **Entry:** a correct general solution, or the BST walk with a hint.
- **Mid:** the BST walk unaided.
- **Senior:** all of Mid plus the general binary-tree version.
