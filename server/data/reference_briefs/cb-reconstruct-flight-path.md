# Reference brief — cb-reconstruct-flight-path: "Reconstruct an Itinerary"

## What this question is really testing
Can the candidate find an Eulerian path (Hierholzer's algorithm) with lexical ordering, and see why greedy smallest-next fails without backtracking.

## Concept anchors (demonstrated capability, not keywords)
- **Builds adjacency lists sorted lexically.**
- **Hierholzer's algorithm**: follow edges until stuck, then add the airport to the path; reverse at the end.
- **Or backtracking DFS** trying destinations in order, undoing dead ends.
- **States O(E log E)** for Hierholzer's with sorting.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy smallest destination without backtracking (strands tickets); revisits tickets.
- **Good (3–4):** correct backtracking DFS in lexical order.
- **Great (5):** Hierholzer's algorithm with the dead-end reasoning explained.

## Brute-force approach
Backtracking over tickets in sorted order: exponential worst case.

## Optimal approach
Hierholzer's algorithm with sorted adjacency. O(E log E).

## Edge cases a strong answer handles
A dead-end destination that sorts first; repeated tickets; a single ticket.

## Leveling bands
- **Entry:** (rarely asked) backtracking with help.
- **Mid:** backtracking unaided.
- **Senior:** Hierholzer's algorithm unaided.
