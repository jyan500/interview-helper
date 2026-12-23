# Reference brief — cb-same-binary-tree: "Identical Trees"

## What this question is really testing
Can the candidate compare two trees in lockstep, handling the cases where one side is missing.

## Concept anchors (demonstrated capability, not keywords)
- **Compares both trees together**: both empty is equal, one empty is not, values must match, then both children.
- **Recursive or iterative** with a stack or queue of pairs.
- **States O(min(n, m)) time** (stops at the first difference) and O(h) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares only values in some traversal (two different shapes can share an in-order walk).
- **Good (3–4):** a correct lockstep comparison with complexity.
- **Great (5):** lockstep comparison with the traversal-only pitfall explained.

## Brute-force approach
Serialize both trees with null markers and compare: O(n + m).

## Optimal approach
Recursive lockstep comparison. O(min(n, m)) time, O(h) space.

## Edge cases a strong answer handles
Both empty; one empty; same values in different shapes.

## Leveling bands
- **Entry:** a correct recursive comparison.
- **Mid:** recursive and iterative versions.
- **Senior:** all of Mid quickly, plus why a plain traversal isn't enough.
