# Reference brief — cb-course-schedule: "Finish Every Course"

## What this question is really testing
Can the candidate model prerequisites as a directed graph and recognize that the question is whether it has a cycle, answered with topological sort or DFS coloring.

## Concept anchors (demonstrated capability, not keywords)
- **Builds the directed graph** with the right edge direction.
- **Detects a cycle** with Kahn's algorithm (in-degrees, count processed nodes) or DFS with three states.
- **Explains why a visited set alone isn't enough** for directed cycle detection.
- **States O(n + edges) time and space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** uses undirected cycle detection; a single visited set that flags shared prerequisites as cycles; exponential path enumeration.
- **Good (3–4):** Kahn's algorithm or DFS coloring, correct, with complexity.
- **Great (5):** either method explained with the three-state reasoning, plus how to return an actual order.

## Brute-force approach
Repeatedly take any course whose prerequisites are all done until no progress: O(n x (n + edges)).

## Optimal approach
Kahn's algorithm: start from courses with in-degree 0, remove edges, check all n get processed. O(n + edges).

## Edge cases a strong answer handles
No prerequisites; a self-contained cycle among a subset; disconnected groups of courses; long chains.

## Leveling bands
- **Entry:** a correct cycle check with guidance on direction.
- **Mid:** Kahn's or DFS coloring unaided.
- **Senior:** all of Mid, returning a valid order, and discussing recursion depth for DFS on 2000 nodes.
