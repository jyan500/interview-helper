# Reference brief — cb-dota2-senate: "Senate Voting Rounds"

## What this question is really testing
Can the candidate simulate a round-based elimination with two queues of positions instead of rescanning the string.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps two queues of senator positions**, one per party.
- **Compares the front of each**: the earlier one removes the other and rejoins at position + n (the next round).
- **Explains why banning the next opponent is the best move.**
- **States O(n) time** (each senator is removed at most once).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** removes the first opponent in the string rather than the next one in turn order; O(n^2) rescans.
- **Good (3–4):** a correct simulation, possibly slower.
- **Great (5):** the two-queue simulation with the + n trick explained.

## Brute-force approach
Simulate rounds directly over the string: O(n^2).

## Optimal approach
Two queues of positions; the winner of each comparison rejoins at position + n. O(n).

## Edge cases a strong answer handles
One senator; all one party; alternating parties.

## Leveling bands
- **Entry:** a correct but slower simulation.
- **Mid:** the two-queue simulation with a hint.
- **Senior:** the two-queue simulation unaided.
