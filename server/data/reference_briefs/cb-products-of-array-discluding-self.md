# Reference brief — cb-products-of-array-discluding-self: "Product of All Others"

## What this question is really testing
Can the candidate split 'everything except i' into 'everything before i' times 'everything after i' and compute both in two passes, without division.

## Concept anchors (demonstrated capability, not keywords)
- **Uses prefix and suffix products.**
- **Explains why division is fragile** (zeros, and the stated ban).
- **Reduces extra space to O(1)** beyond the output by folding the suffix pass into the answer.
- **States O(n) time** and handles one or more zeros.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** uses division (breaks on zero); or the O(n^2) double loop only.
- **Good (3–4):** prefix and suffix arrays, correct, O(n) time and O(n) extra space.
- **Great (5):** the two-pass, O(1) extra space version with zeros handled and explained.

## Brute-force approach
For each position multiply all others: O(n^2).

## Optimal approach
A forward pass of prefix products into the answer, then a backward pass multiplying in suffix products. O(n) time, O(1) extra space.

## Edge cases a strong answer handles
One zero (only that position is non-zero); two zeros (all zero); negatives; length 2.

## Leveling bands
- **Entry:** prefix and suffix arrays with a hint.
- **Mid:** the two-pass solution unaided.
- **Senior:** the O(1)-extra-space version quickly, with zero cases reasoned out.
