# Reference brief — cb-valid-binary-search-tree: "Check a Binary Search Tree"

## What this question is really testing
Can the candidate see that each node must respect bounds inherited from all its ancestors, not just its parent, and check them in one traversal.

## Concept anchors (demonstrated capability, not keywords)
- **Passes a (low, high) range down the tree**, tightening it at each step.
- **Or checks that an in-order traversal is strictly increasing.**
- **Shows the parent-only check failing** on an example like [5, 1, 4, null, null, 3, 6].
- **Handles extreme values** (bounds as null or wider types) and duplicates (invalid).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares each node only with its children; allows equal values; uses sentinel bounds that break at the integer limits.
- **Good (3–4):** range passing or in-order check, correct, with O(n) complexity.
- **Great (5):** either method with the counterexample to the parent-only check and the extreme-value handling.

## Brute-force approach
For each node, compare it with every value in both subtrees: O(n^2).

## Optimal approach
DFS with an open (low, high) range, or in-order traversal checking strict increase. O(n) time, O(h) space.

## Edge cases a strong answer handles
Duplicates (invalid); values at the 32-bit limits; a violation deep in a subtree; a single node.

## Leveling bands
- **Entry:** a correct check, possibly after seeing the parent-only check fail.
- **Mid:** range passing or in-order unaided.
- **Senior:** both methods with their trade-offs, and iterative versions for deep trees.
