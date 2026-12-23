# Reference brief — cb-critical-edges-in-minimum-spanning-tree: "Critical Edges of a Minimum Spanning Tree"

## What this question is really testing
Can the candidate classify edges by rerunning Kruskal's with an edge excluded (critical test) or forced in (pseudo-critical test).

## Concept anchors (demonstrated capability, not keywords)
- **Computes the base MST weight** with Kruskal's.
- **Critical**: excluding the edge raises the MST weight or disconnects the graph.
- **Pseudo-critical**: not critical, and forcing it in still gives the base weight.
- **States O(E^2 x alpha(n))** for 2E reruns.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only reports the edges of one MST; confuses the two definitions.
- **Good (3–4):** a correct exclude/force classification.
- **Great (5):** the classification with both definitions explained and complexity stated.

## Brute-force approach
Enumerate every spanning tree: exponential.

## Optimal approach
Kruskal's rerun per edge, excluded and forced. O(E^2 log E).

## Edge cases a strong answer handles
All equal weights; a bridge edge (always critical); a heaviest edge on a cycle (neither).

## Leveling bands
- **Entry:** (rarely asked) the idea with help.
- **Mid:** the classification with hints.
- **Senior:** the classification unaided.
