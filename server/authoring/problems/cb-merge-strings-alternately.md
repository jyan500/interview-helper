# Reference brief — cb-merge-strings-alternately: "Interleave Two Words"

## What this question is really testing
A warm-up on two-pointer iteration over sequences of different lengths.

## Concept anchors (demonstrated capability, not keywords)
- **Advances two indices** and stops each one at its own string's end.
- **Appends the leftover tail** correctly.
- **Builds the result efficiently** (a list or builder rather than repeated string concatenation in languages where that is quadratic).
- **States O(m + n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** stops at the shorter string and loses the tail; index errors.
- **Good (3–4):** a correct two-index loop with complexity.
- **Great (5):** a clean loop, the tail handled, and string-building cost mentioned.

## Brute-force approach
Zip the common part, then add both tails: O(m + n).

## Optimal approach
Two indices advancing alternately until both strings are used. O(m + n) time.

## Edge cases a strong answer handles
Equal lengths; one string much longer; single letters.

## Leveling bands
- **Entry:** a correct loop.
- **Mid:** a correct loop with the tail and complexity.
- **Senior:** trivially correct; mention efficient string building.
