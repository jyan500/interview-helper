# Reference brief — cb-three-integer-sum: "Triplets Summing to Zero"

## What this question is really testing
Can the candidate reduce a 3-sum to repeated 2-sums on a sorted list with two pointers, and skip duplicates without a set of results.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts, fixes one value, and runs two pointers** on the rest.
- **Skips duplicate fixed values and duplicate pointer values** so each triplet appears once.
- **States O(n^2) time** and O(1) extra space beyond the sort and output.
- **Can contrast with a hash-set approach** and its de-duplication cost.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** O(n^3) with a set of sorted tuples and no improvement; duplicate triplets in the output.
- **Good (3–4):** sort plus two pointers, with de-duplication possibly via a set; complexity stated.
- **Great (5):** sort plus two pointers with in-place duplicate skipping and the reasoning for O(n^2).

## Brute-force approach
Check every triple and de-duplicate with a set of sorted tuples: O(n^3).

## Optimal approach
Sort; for each distinct first value, two pointers find pairs summing to its negative. O(n^2) time.

## Edge cases a strong answer handles
All zeros (one triplet); no triplet; many duplicates; only negative or only positive values.

## Leveling bands
- **Entry:** sort plus two pointers with hints on duplicates.
- **Mid:** the two-pointer solution unaided with duplicates skipped.
- **Senior:** all of Mid, and the generalization to k-sum.
