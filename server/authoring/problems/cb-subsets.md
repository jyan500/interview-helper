# Reference brief — cb-subsets: "All Subsets"

## What this question is really testing
Can the candidate enumerate the power set with backtracking, an iterative doubling, or bitmasks.

## Concept anchors (demonstrated capability, not keywords)
- **Backtracking**: include or skip each value.
- **Or iterative doubling**: each value is added to every subset so far.
- **Or bitmasks** 0 to 2^n - 1.
- **States O(n x 2^n)** (output size).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** misses the empty set; produces duplicates.
- **Good (3–4):** a correct enumeration.
- **Great (5):** two methods compared, with the output-size complexity.

## Brute-force approach
Bitmask enumeration: O(n x 2^n).

## Optimal approach
Backtracking or doubling. O(n x 2^n) time and output.

## Edge cases a strong answer handles
One value; negative values.

## Leveling bands
- **Entry:** a correct enumeration with help.
- **Mid:** backtracking unaided.
- **Senior:** all of Mid quickly.
