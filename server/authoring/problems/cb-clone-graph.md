# Reference brief — cb-clone-graph: "Clone a Graph"

## What this question is really testing
Can the candidate deep-copy a graph with cycles, using a map from original to copy so each node is created once.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a map from original node to its copy**, created on first visit.
- **BFS or DFS** over the graph, adding copied neighbors to each copy.
- **Handles cycles** (the map stops infinite recursion).
- **States O(V + E).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** creates duplicate copies of the same node; infinite recursion on cycles; reuses original nodes.
- **Good (3–4):** a correct BFS or DFS clone with a map.
- **Great (5):** the clone with cycle handling explained and both traversals compared.

## Brute-force approach
Rebuild the graph from its adjacency list by value.

## Optimal approach
BFS or DFS with an original-to-copy map. O(V + E).

## Edge cases a strong answer handles
Empty graph; a single node; cycles; a fully connected graph.

## Leveling bands
- **Entry:** a correct clone with help.
- **Mid:** the map-based clone unaided.
- **Senior:** all of Mid quickly.
