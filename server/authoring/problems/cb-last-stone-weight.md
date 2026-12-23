# Reference brief — cb-last-stone-weight: "Smash the Heaviest Stones"

## What this question is really testing
Can the candidate recognize a 'repeatedly take the largest' process and use a max-heap instead of re-sorting.

## Concept anchors (demonstrated capability, not keywords)
- **Simulates the rules exactly**, including the equal-weight case and pushing the remainder back.
- **Chooses a max-heap** and explains why re-sorting each round is wasteful.
- **Handles languages with only a min-heap** (negating weights).
- **States O(n log n) time and O(n) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** smashes stones in input order or only once; mishandles the equal case; returns the wrong value when nothing is left.
- **Good (3–4):** a correct simulation with sorting each round, or a heap with complexity stated.
- **Great (5):** the heap simulation with the min-heap negation explained and correct handling of the empty end.

## Brute-force approach
Sort, smash the two largest, insert the remainder, repeat: O(n^2 log n).

## Optimal approach
Max-heap: pop two, push the difference if non-zero, until at most one remains. O(n log n) time, O(n) space.

## Edge cases a strong answer handles
A single stone; all stones equal; every pair cancelling (answer 0).

## Leveling bands
- **Entry:** a correct simulation, sorting each time is acceptable.
- **Mid:** the heap solution with complexity.
- **Senior:** all of Mid quickly, noting the min-heap negation and why a heap fits 'repeatedly take the max'.
