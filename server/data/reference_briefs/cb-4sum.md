# Reference brief — cb-4sum: "Quadruplets Reaching a Target"

## What this question is really testing
Can the candidate generalize 3Sum: fix two values, two-pointer the rest, and skip duplicates at every level.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts, fixes two indices, and runs two pointers** on the remainder.
- **Skips duplicate values at each of the four positions** so each quadruplet appears once.
- **States O(n^3) time**, and can describe the general k-sum recursion.
- **Mentions overflow** for sums of four large values in fixed-width languages.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** O(n^4) with a set of tuples and no improvement; duplicate quadruplets.
- **Good (3–4):** sort plus two fixed indices plus two pointers, with de-duplication.
- **Great (5):** the O(n^3) solution with clean duplicate skipping, the k-sum generalization, and overflow noted.

## Brute-force approach
Check every group of four and de-duplicate: O(n^4).

## Optimal approach
Sort; two nested fixed indices; two pointers. O(n^3) time.

## Edge cases a strong answer handles
Fewer than four values (none); all equal values; large values whose sum overflows 32 bits.

## Leveling bands
- **Entry:** sort and two pointers with help on duplicates.
- **Mid:** the O(n^3) solution unaided.
- **Senior:** all of Mid with the k-sum recursion.
