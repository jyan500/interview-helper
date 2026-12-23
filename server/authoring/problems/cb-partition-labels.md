# Reference brief — cb-partition-labels: "Split So Letters Don't Repeat Across Parts"

## What this question is really testing
Can the candidate record each letter's last position and extend the current part until it covers every letter in it.

## Concept anchors (demonstrated capability, not keywords)
- **Records the last index of each letter.**
- **Extends the current part's end** to the furthest last index seen, cutting when the scan reaches it.
- **Explains why cutting as early as possible maximizes the number of parts.**
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** cuts at each new letter; checks all cut sets.
- **Good (3–4):** the last-index greedy, correct.
- **Great (5):** the greedy with its argument.

## Brute-force approach
Try every set of cuts and keep the most parts: O(n x 2^n).

## Optimal approach
Last-index greedy in one pass. O(n) time.

## Edge cases a strong answer handles
One letter repeated; all distinct letters; one long part.

## Leveling bands
- **Entry:** the greedy with a hint.
- **Mid:** the greedy unaided.
- **Senior:** all of Mid quickly.
