# Reference brief — cb-count-good-nodes-in-binary-tree: "Count Unbeaten Nodes"

## What this question is really testing
Can the candidate carry the maximum value seen so far down a traversal.

## Concept anchors (demonstrated capability, not keywords)
- **Passes the path maximum down** through DFS or BFS.
- **Counts a node when its value is at least that maximum** (equal counts as good).
- **States O(n) time and O(h) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares only with the parent; counts equal values as not good.
- **Good (3–4):** a correct traversal with the running maximum.
- **Great (5):** the solution plus an iterative version for deep trees.

## Brute-force approach
For each node, re-walk its path from the root: O(n x h).

## Optimal approach
DFS passing the maximum so far. O(n) time, O(h) space.

## Edge cases a strong answer handles
A single node; equal values along a path; a decreasing chain.

## Leveling bands
- **Entry:** a correct DFS.
- **Mid:** the DFS unaided.
- **Senior:** all of Mid quickly.
