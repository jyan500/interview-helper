# Reference brief — cb-balanced-binary-tree: "Height-Balanced Tree Check"

## What this question is really testing
Can the candidate reason recursively about trees: define a subtree's height, check a condition at every node, and
notice that computing heights from scratch at each node repeats work. An entry-level problem: correctness and a clear
recursive structure matter most; the single-pass optimization is what separates a strong answer.

## Concept anchors (demonstrated capability, not keywords)
- **Checks every node, not just the root.** Explains that balance must hold at each node, and can show a tree whose
  root looks balanced but has an unbalanced subtree.
- **A correct height definition**, including the empty subtree (height 0), used consistently.
- **Combines height and balance in one pass:** returns the height bottom-up and signals "unbalanced" (for example
  with -1) so the work is done once per node, and explains why this is O(n) rather than O(n^2).
- **Builds or walks the level-order input correctly**, including missing children and the empty tree.
- **Edge cases:** empty tree, a single node, a long one-sided chain, and recursion depth on a 5000-node chain.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares only the root's two subtree heights; or cannot define height; code does not handle missing
  children or the empty tree.
- **Good (3–4):** a correct top-down solution that computes height at every node (O(n^2) worst case, O(n log n) when
  balanced), with complexity stated correctly. May need a hint to see the repeated work.
- **Great (5):** the single bottom-up pass with an early "unbalanced" signal, O(n) time and O(h) space, correct
  handling of the input format, and awareness that very deep trees can overflow the call stack (iterative version or
  raising the limit).

## Brute-force approach
For every node, compute the heights of its left and right subtrees with a separate recursive height function and
compare them. O(n^2) time in the worst case (a chain), O(h) space for recursion.

## Optimal approach
Post-order traversal that returns each subtree's height, or -1 as soon as any subtree is unbalanced or the two
heights differ by more than 1, propagating -1 upward. O(n) time, O(h) space (h = tree height; O(n) for a chain).

## Edge cases a strong answer handles
Empty list (balanced); single node; a chain leaning one way (unbalanced from 3 nodes); trees where the imbalance is
deep in a subtree while the root's subtrees have equal height; nulls in the level-order list and omitted trailing
nulls.

## Leveling bands
- **Entry:** a correct solution, either top-down or bottom-up, with correct complexity for what they wrote. Clears the
  bar with the O(n^2) version if they can explain it.
- **Mid:** reaches the O(n) bottom-up pass, possibly after a nudge, and handles the edge cases unprompted.
- **Senior:** goes straight to the O(n) pass, explains the trade-off, and raises recursion depth on large inputs.
