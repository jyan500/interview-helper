# Reference brief — cb-binary-tree-maximum-path-sum: "Largest Path Sum in a Tree"

## What this question is really testing
Can the candidate separate what a node returns to its parent (the best downward path through it) from the best path that bends at it, and drop negative branches.

## Concept anchors (demonstrated capability, not keywords)
- **Returns the best one-sided gain** (node value plus the better child's gain, ignoring negative gains).
- **Updates a global best with the path that bends at the node** (value + left gain + right gain).
- **Handles all-negative trees** (the answer is the largest single value, not 0).
- **States O(n) time and O(h) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns left + right + value to the parent (not a valid path); initializes the best to 0; only considers root-to-leaf paths.
- **Good (3–4):** a correct post-order solution with the two quantities, complexity stated.
- **Great (5):** the solution with a clear explanation of returned versus recorded values, negatives clamped, and all-negative trees traced.

## Brute-force approach
For every pair of nodes, sum the path between them: O(n^2) or worse.

## Optimal approach
Post-order DFS returning max(0, best downward gain) and updating the best bend. O(n) time, O(h) space.

## Edge cases a strong answer handles
A single node; all negative values; the best path entirely inside a subtree; a long chain.

## Leveling bands
- **Entry:** (rarely asked) a correct solution with heavy guidance.
- **Mid:** the post-order solution after hints about the two quantities.
- **Senior:** the solution unaided, explained cleanly, with deep-tree recursion addressed.
