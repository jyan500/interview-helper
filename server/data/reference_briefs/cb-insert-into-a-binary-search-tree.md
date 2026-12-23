# Reference brief — cb-insert-into-a-binary-search-tree: "Insert Into a Search Tree"

## What this question is really testing
Can the candidate walk down a BST and attach a new leaf at the right spot.

## Concept anchors (demonstrated capability, not keywords)
- **Walks down comparing with each node** until the needed child is missing.
- **Attaches the new node there** and returns the original root (or the new node for an empty tree).
- **States O(h) time**, O(1) space iteratively.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** rebuilds the tree; inserts at the root and breaks the ordering.
- **Good (3–4):** a correct recursive or iterative insert.
- **Great (5):** the iterative insert with the empty-tree case.

## Brute-force approach
Collect all values, add val, rebuild a tree: O(n log n).

## Optimal approach
Walk down and attach a leaf. O(h) time.

## Edge cases a strong answer handles
Empty tree; val smaller or larger than everything; a skewed tree.

## Leveling bands
- **Entry:** a correct insert.
- **Mid:** the iterative insert unaided.
- **Senior:** all of Mid quickly, plus balancing concerns.
