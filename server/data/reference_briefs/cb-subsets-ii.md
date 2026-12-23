# Reference brief — cb-subsets-ii: "All Subsets Without Repeats"

## What this question is really testing
Can the candidate avoid duplicate subsets by sorting and skipping equal values at the same depth.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts first** so equal values are adjacent.
- **Skips a value equal to the previous one at the same depth.**
- **Or counts each value and chooses how many copies** to include.
- **States O(n x 2^n).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** de-duplicates with a set of unsorted lists (misses duplicates); produces repeated subsets.
- **Good (3–4):** correct backtracking, possibly with a set of sorted tuples.
- **Great (5):** the same-depth skip or the count-based method, explained.

## Brute-force approach
Every subset, de-duplicated by sorting: O(n x 2^n).

## Optimal approach
Sorted backtracking with the duplicate skip. O(n x 2^n).

## Edge cases a strong answer handles
All equal values; no duplicates; one value.

## Leveling bands
- **Entry:** a correct solution with a set.
- **Mid:** the duplicate skip unaided.
- **Senior:** all of Mid quickly.
