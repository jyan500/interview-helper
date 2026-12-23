# Reference brief — cb-binary-tree-from-preorder-and-inorder-traversal: "Rebuild a Tree From Two Walks"

## What this question is really testing
Can the candidate use pre-order to find each root and in-order to split its subtrees, recursively, without quadratic slicing.

## Concept anchors (demonstrated capability, not keywords)
- **The first pre-order value is the root**; its in-order position splits left and right subtrees.
- **Uses a value-to-index map** for O(1) splits.
- **Advances a pre-order pointer** instead of slicing lists (O(n) instead of O(n^2)).
- **Explains why distinct values are needed.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** mixes up which walk gives the root; slicing and searching each level giving O(n^2) without noticing.
- **Good (3–4):** a correct recursive rebuild, maybe with slicing.
- **Great (5):** the O(n) version with a map and a pointer, plus the distinct-values requirement.

## Brute-force approach
Recursively slice both lists around the root: O(n^2).

## Optimal approach
Recursion with an in-order index map and a moving pre-order pointer. O(n) time and space.

## Edge cases a strong answer handles
A single node; left-only or right-only chains; a full tree.

## Leveling bands
- **Entry:** a correct rebuild with help.
- **Mid:** the rebuild unaided, ideally with a map.
- **Senior:** the O(n) version and the post-order variant.
