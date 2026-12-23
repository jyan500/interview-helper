# Reference brief — cb-non-overlapping-intervals: "Fewest Intervals to Remove"

## What this question is really testing
Can the candidate apply the interval-scheduling greedy (keep the interval that ends first) and justify it.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts by end time** and keeps an interval whenever it starts at or after the last kept end.
- **Counts the rest as removals.**
- **Explains why ending first is optimal** (it leaves the most room).
- **Applies the touching rule** and states O(n log n).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts by start and keeps the first; removes the longest interval greedily without proof.
- **Good (3–4):** the end-time greedy, correct.
- **Great (5):** the greedy with the exchange argument.

## Brute-force approach
Try every subset to keep: exponential.

## Optimal approach
Sort by end, keep greedily. O(n log n).

## Edge cases a strong answer handles
No overlaps (0); all identical; one interval covering the rest.

## Leveling bands
- **Entry:** a greedy with a hint.
- **Mid:** the end-time greedy with justification.
- **Senior:** all of Mid quickly.
