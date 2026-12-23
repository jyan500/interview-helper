# Reference brief — cb-range-sum-query-2d-immutable: "Rectangle Sums in a Matrix"

## What this question is really testing
Can the candidate build a 2-D prefix-sum table and answer each rectangle with inclusion-exclusion.

## Concept anchors (demonstrated capability, not keywords)
- **Builds prefix[r][c] = sum of the rectangle from (0, 0)** with an extra zero row and column.
- **Answers with inclusion-exclusion**: total - top strip - left strip + overlap.
- **States O(rows x columns) to build, O(1) per query.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sums each rectangle on demand; off-by-one errors in the inclusion-exclusion.
- **Good (3–4):** a correct 2-D prefix-sum table.
- **Great (5):** the table with the padding trick and the formula derived.

## Brute-force approach
Sum every cell of each rectangle: O(rows x columns) per query.

## Optimal approach
2-D prefix sums with inclusion-exclusion. O(1) per query.

## Edge cases a strong answer handles
Single-cell rectangles; the whole matrix; negative values.

## Leveling bands
- **Entry:** per-row prefix sums, or the 2-D table with help.
- **Mid:** the 2-D table unaided.
- **Senior:** all of Mid plus the mutable-matrix follow-up (2-D Fenwick tree).
