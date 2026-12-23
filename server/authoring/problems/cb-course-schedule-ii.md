# Reference brief — cb-course-schedule-ii: "Order to Take Every Course"

## What this question is really testing
Can the candidate produce a topological order (Kahn's algorithm or DFS post-order) and detect cycles.

## Concept anchors (demonstrated capability, not keywords)
- **Kahn's algorithm**: start from in-degree-0 courses, remove their edges, repeat.
- **Or DFS post-order reversed**, with three-state cycle detection.
- **Returns [] when not every course was ordered** (a cycle).
- **States O(n + prerequisites).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** orders by course label; misses cycles; wrong edge direction.
- **Good (3–4):** a correct Kahn's or DFS ordering.
- **Great (5):** either method with cycle detection explained and the edge direction right.

## Brute-force approach
Repeatedly pick any course whose prerequisites are taken: O(n x (n + E)).

## Optimal approach
Kahn's algorithm. O(n + E).

## Edge cases a strong answer handles
No prerequisites (any order); a cycle; disconnected groups.

## Leveling bands
- **Entry:** a correct order with help.
- **Mid:** Kahn's or DFS unaided.
- **Senior:** all of Mid plus why any topological order is acceptable.
