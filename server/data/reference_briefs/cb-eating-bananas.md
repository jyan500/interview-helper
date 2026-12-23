# Reference brief — cb-eating-bananas: "Slowest Eating Speed"

## What this question is really testing
Can the candidate binary search over the answer: notice that 'can finish at speed k' is monotonic in k, and search the range of speeds instead of the input.

## Concept anchors (demonstrated capability, not keywords)
- **Writes the feasibility check**: hours(k) = sum of ceil(pile / k), compared with h.
- **Argues monotonicity** (a faster speed never takes longer) to justify binary search.
- **Bounds the search** from 1 to max(piles) and finds the smallest feasible k.
- **States O(n log max(piles)) time** and uses integer ceiling division.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tries speeds one by one with no bound; uses average-based formulas; floating-point ceiling errors.
- **Good (3–4):** a correct binary search on k with the feasibility check and complexity.
- **Great (5):** binary search with the monotonicity argument, correct bounds, and a note on large values.

## Brute-force approach
Try k = 1, 2, 3, ... until feasible: O(n x max(piles)).

## Optimal approach
Binary search k in [1, max(piles)] for the smallest k with hours(k) <= h. O(n log max(piles)).

## Edge cases a strong answer handles
h equal to the number of piles (answer max(piles)); a single pile; very large h (answer 1).

## Leveling bands
- **Entry:** binary search on the answer after a hint.
- **Mid:** the search on the answer unaided with correct bounds.
- **Senior:** all of Mid, naming the 'search the answer space' pattern and other problems it solves.
