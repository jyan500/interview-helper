# Reference brief — cb-redundant-connection: "Find the Extra Edge"

## What this question is really testing
Can the candidate use union-find to find the first edge that closes a cycle, and see why that is also the last cycle edge in input order.

## Concept anchors (demonstrated capability, not keywords)
- **Unions edges in order** and returns the first edge whose endpoints are already connected.
- **Explains why that edge satisfies 'last in the input'** among the cycle's edges.
- **Uses path compression.** States near O(n).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** removes edges one at a time and re-checks connectivity (O(n^2)) without improvement.
- **Good (3–4):** a correct union-find.
- **Great (5):** union-find with the 'last occurrence' argument.

## Brute-force approach
Try removing each edge from the end and test whether the rest is a tree: O(n^2).

## Optimal approach
Union-find in input order; the first edge joining an already connected pair. Near O(n).

## Edge cases a strong answer handles
A cycle through all nodes; the extra edge first in the list; small n.

## Leveling bands
- **Entry:** a correct but slower solution, or union-find with a hint.
- **Mid:** union-find unaided.
- **Senior:** all of Mid plus the directed-graph variant.
