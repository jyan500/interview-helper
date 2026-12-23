# Reference brief — cb-single-threaded-cpu: "Single-Threaded Task Order"

## What this question is really testing
Can the candidate simulate a scheduler with tasks sorted by arrival and a min-heap of available tasks keyed by (length, index).

## Concept anchors (demonstrated capability, not keywords)
- **Sorts tasks by enqueue time** (keeping original indices).
- **Pushes arrived tasks into a heap** keyed by (processing time, index).
- **Jumps the clock forward** when idle with nothing available.
- **States O(n log n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts once by processing time and ignores arrival; steps the clock one unit at a time (too slow for 10^9).
- **Good (3–4):** a correct heap simulation.
- **Great (5):** the simulation with the idle jump and the tie-breaking explained.

## Brute-force approach
At each decision, scan all unfinished tasks for the best available one: O(n^2).

## Optimal approach
Sort by arrival, min-heap of available tasks, jump the clock when idle. O(n log n).

## Edge cases a strong answer handles
Simultaneous arrivals; ties on length; long idle gaps.

## Leveling bands
- **Entry:** a correct but slower simulation.
- **Mid:** the heap simulation with the idle jump.
- **Senior:** all of Mid quickly.
