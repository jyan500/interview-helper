# Reference brief — cb-copy-linked-list-with-random-pointer: "Copy a List With Random Links"

## What this question is really testing
Can the candidate deep-copy a structure with arbitrary cross links, mapping old nodes to new ones (a hash map, or interleaving copies into the list).

## Concept anchors (demonstrated capability, not keywords)
- **Maps each original node to its copy** in a first pass, then wires next and random links in a second.
- **Or interleaves copies** (A, A', B, B', ...) to set random links without a map, then separates the lists, for O(1) extra space.
- **Never links a copy to an original node.**
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** copies values only, pointing random links at original nodes; a single pass that hits uncreated nodes.
- **Good (3–4):** the two-pass hash-map copy.
- **Great (5):** the hash map plus the interleaving O(1)-space method.

## Brute-force approach
For each node, find its random target's position by scanning: O(n^2).

## Optimal approach
Hash map from original to copy, two passes. O(n) time, O(n) space; interleaving for O(1) extra.

## Edge cases a strong answer handles
Empty list; random pointing to itself; random null everywhere.

## Leveling bands
- **Entry:** the hash-map copy with help.
- **Mid:** the two-pass copy unaided.
- **Senior:** the interleaving method unaided.
