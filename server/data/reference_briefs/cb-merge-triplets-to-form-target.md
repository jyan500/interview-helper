# Reference brief — cb-merge-triplets-to-form-target: "Build a Target Triplet"

## What this question is really testing
Can the candidate see that merging only takes maxima, so a triplet exceeding target anywhere is useless, and the rest just need to cover each target value.

## Concept anchors (demonstrated capability, not keywords)
- **Discards triplets with any value above the target's.**
- **Checks that the remaining triplets hit each target coordinate exactly** somewhere.
- **Explains why merging all usable triplets gives the best result.**
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tries merge sequences; includes triplets that overshoot.
- **Good (3–4):** a correct filter-and-cover greedy.
- **Great (5):** the greedy with a clear argument about maxima.

## Brute-force approach
Every subset's elementwise maximum: exponential.

## Optimal approach
Filter, then mark which coordinates are matched. O(n).

## Edge cases a strong answer handles
A triplet equal to target; one coordinate never reachable; all triplets too big.

## Leveling bands
- **Entry:** the greedy with a hint.
- **Mid:** the greedy with its argument.
- **Senior:** all of Mid quickly.
