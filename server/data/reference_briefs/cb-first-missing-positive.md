# Reference brief — cb-first-missing-positive: "Smallest Missing Positive"

## What this question is really testing
Can the candidate meet O(n) time and O(1) space by using the array itself as a hash table: placing each value v in 1..n at index v - 1.

## Concept anchors (demonstrated capability, not keywords)
- **Notes the answer is in 1..n + 1.**
- **Cyclic placement**: swap each in-range value to its home index until it's there or a duplicate blocks it.
- **Or marks presence by negating** after clearing out-of-range values.
- **Explains the O(n) bound** (each swap places a value permanently).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts (O(n log n)) or uses a set (O(n) space) without addressing the constraint.
- **Good (3–4):** a set-based solution, then the in-place idea with hints.
- **Great (5):** cyclic placement or negation marking, with the amortized O(n) argument.

## Brute-force approach
A set of values and a counter: O(n) space.

## Optimal approach
Cyclic placement into index v - 1, then scan. O(n) time, O(1) extra space.

## Edge cases a strong answer handles
No positives (1); 1..n all present (n + 1); duplicates; large values.

## Leveling bands
- **Entry:** a set-based solution with the constraint discussed.
- **Mid:** the in-place idea with hints.
- **Senior:** the in-place solution unaided.
