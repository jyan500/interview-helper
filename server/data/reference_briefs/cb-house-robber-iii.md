# Reference brief — cb-house-robber-iii: "Non-Adjacent Rewards in a Tree"

## What this question is really testing
Can the candidate do DP on a tree: each node returns its best total with and without itself taken.

## Concept anchors (demonstrated capability, not keywords)
- **Returns a pair per node**: (best if taken, best if not taken).
- **Combines**: taken = value + children's not-taken; not taken = sum of each child's better option.
- **Explains why taking every other level fails.**
- **States O(n) time and O(h) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** alternating levels; recursion without memoization that recomputes grandchildren (exponential).
- **Good (3–4):** memoized recursion on (node, can take), correct.
- **Great (5):** the pair-returning post-order DP explained clearly.

## Brute-force approach
Try every set of nodes with no parent-child pair: exponential.

## Optimal approach
Post-order DP returning (take, skip) per node. O(n) time, O(h) space.

## Edge cases a strong answer handles
A single node; a chain; a large value deep in the tree.

## Leveling bands
- **Entry:** a memoized solution with help.
- **Mid:** the pair DP with a hint.
- **Senior:** the pair DP unaided, compared with the array version.
