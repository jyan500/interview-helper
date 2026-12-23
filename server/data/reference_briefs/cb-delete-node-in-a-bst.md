# Reference brief — cb-delete-node-in-a-bst: "Delete From a Search Tree"

## What this question is really testing
Can the candidate handle the three deletion cases (no child, one child, two children) and keep the BST ordering.

## Concept anchors (demonstrated capability, not keywords)
- **Finds the node** by walking down.
- **No or one child**: replace the node with its child (or nothing).
- **Two children**: replace its value with the in-order successor (or predecessor) and delete that node from the right subtree.
- **States O(h) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** deletes the node and drops its subtrees; breaks the ordering with the two-children case.
- **Good (3–4):** a correct recursive delete covering all three cases.
- **Great (5):** all three cases explained and traced, including deleting the root.

## Brute-force approach
Collect the remaining values and rebuild a search tree: O(n log n).

## Optimal approach
Recursive delete with the successor replacement. O(h) time.

## Edge cases a strong answer handles
Key not present; deleting the root; deleting a leaf; a node with two children.

## Leveling bands
- **Entry:** a correct delete with help on the two-children case.
- **Mid:** all three cases unaided.
- **Senior:** all of Mid plus iterative deletion.
