# Reference brief — cb-count-squares: "Count Squares From Points"

## What this question is really testing
Can the candidate count squares by choosing the diagonal corner from stored points and multiplying the counts of the other two corners.

## Concept anchors (demonstrated capability, not keywords)
- **Stores point counts** in a hash map.
- **For each stored point diagonal to the query** (same distance in x and y, non-zero), multiplies the counts of the two remaining corners.
- **Counts duplicates as separate ways.**
- **States O(distinct points) per count.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks only one orientation; counts zero-area squares; ignores duplicates.
- **Good (3–4):** a correct diagonal-based count.
- **Great (5):** the diagonal method with duplicate multiplication explained.

## Brute-force approach
Try every triple of stored points: O(n^3) per count.

## Optimal approach
Hash map of counts; iterate diagonal candidates. O(distinct points) per count.

## Edge cases a strong answer handles
Duplicate points; the query matching a stored point; squares in all four directions.

## Leveling bands
- **Entry:** a correct but slow count.
- **Mid:** the diagonal method unaided.
- **Senior:** all of Mid quickly.
