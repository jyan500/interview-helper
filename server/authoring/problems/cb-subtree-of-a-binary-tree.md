# Reference brief — cb-subtree-of-a-binary-tree: "Tree Inside Another Tree"

## What this question is really testing
Can the candidate combine a traversal with a same-tree check, and see why matching must include every descendant.

## Concept anchors (demonstrated capability, not keywords)
- **Checks same-tree at each node** of root.
- **Requires the whole subtree to match**, not just a prefix of it (the 0 in example 2).
- **States O(n x m) time** for the direct approach; may mention serialization with markers plus string matching, or hashing, for O(n + m).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** matches only values along one path; ignores extra descendants.
- **Good (3–4):** a correct traversal plus same-tree check, with O(n x m).
- **Great (5):** the direct solution plus an O(n + m) idea with the null-marker pitfall explained.

## Brute-force approach
For every node, compare its subtree with subRoot: O(n x m).

## Optimal approach
Same as brute force in practice; O(n + m) with marked serialization and KMP, or Merkle hashing.

## Edge cases a strong answer handles
subRoot equal to root; a match that has extra descendants; repeated values.

## Leveling bands
- **Entry:** a correct direct solution.
- **Mid:** the direct solution with complexity.
- **Senior:** an O(n + m) approach explained correctly.
