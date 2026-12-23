# Reference brief — cb-meeting-rooms-iii: "Which Room Hosts the Most Meetings"

## What this question is really testing
Can the candidate simulate with two heaps: free rooms by number, and busy rooms by (free time, number), including delayed meetings.

## Concept anchors (demonstrated capability, not keywords)
- **Processes meetings by start time.**
- **Releases rooms that are free by the start** into a min-heap of room numbers.
- **Delays a meeting** to the earliest-free room, keeping its duration.
- **Counts per room**, breaking ties by lowest number. O(m log n).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** assigns rooms without delays; picks any free room instead of the lowest; loses the duration.
- **Good (3–4):** a correct simulation, maybe with linear scans (O(m x n)).
- **Great (5):** the two-heap simulation with delays and tie-breaking explained.

## Brute-force approach
Scan every room for each meeting: O(m x n).

## Optimal approach
Two heaps (free rooms, busy rooms by end time). O(m log n).

## Edge cases a strong answer handles
One room; all meetings overlapping; delays that chain.

## Leveling bands
- **Entry:** (rarely asked) a simulation with help.
- **Mid:** the simulation with linear scans.
- **Senior:** the two-heap simulation unaided.
