# Reference brief — cb-lemonade-change: "Making Change at a Stand"

## What this question is really testing
Can the candidate simulate with counters and justify the greedy choice of giving a 10 before three 5s.

## Concept anchors (demonstrated capability, not keywords)
- **Counts 5s and 10s** (20s are never given as change).
- **Prefers a 10 + 5 over three 5s** for a 20, and explains why 5s are more useful to keep.
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tracks only the total money; gives three 5s first and fails valid cases.
- **Good (3–4):** a correct greedy simulation.
- **Great (5):** the greedy with a clear argument for the 10-first choice.

## Brute-force approach
Track every possible (fives, tens) state after each customer.

## Optimal approach
Greedy counters for 5s and 10s. O(n) time, O(1) space.

## Edge cases a strong answer handles
The first customer paying 10 or 20; many 20s in a row; a 20 when only 5s are held.

## Leveling bands
- **Entry:** a correct simulation.
- **Mid:** the greedy with its justification.
- **Senior:** all of Mid quickly.
