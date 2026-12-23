# Reference brief — cb-guess-number-higher-or-lower: "Guess the Hidden Number"

## What this question is really testing
Can the candidate run a binary search against an API instead of an array, reading its return values the right way round.

## Concept anchors (demonstrated capability, not keywords)
- **Binary searches 1..n**, calling guess on the middle.
- **Reads -1 as 'go lower'** and 1 as 'go higher', as the statement defines.
- **Avoids overflow** when computing the middle in fixed-width languages.
- **States O(log n) calls.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** linear guessing; the direction reversed; overflow on large n.
- **Good (3–4):** a correct binary search with the API.
- **Great (5):** a correct search with overflow-safe midpoints and the direction traced.

## Brute-force approach
Guess 1, 2, 3, ...: O(n) calls.

## Optimal approach
Binary search over 1..n using guess. O(log n) calls.

## Edge cases a strong answer handles
n = 1; pick at either end; n near 2^31.

## Leveling bands
- **Entry:** a correct binary search.
- **Mid:** binary search with the API semantics right.
- **Senior:** all of Mid plus overflow handling.
