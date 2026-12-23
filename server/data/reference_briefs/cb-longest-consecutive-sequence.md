# Reference brief — cb-longest-consecutive-sequence: "Longest Run of Consecutive Values"

## What this question is really testing
Can the candidate meet O(n) with a hash set by only counting runs from their first value.

## Concept anchors (demonstrated capability, not keywords)
- **Puts the values in a set** for O(1) lookups.
- **Starts counting only at run starts** (value - 1 not present), which makes it O(n) overall.
- **Explains why** each value is visited a constant number of times.
- **Compares with sorting** (O(n log n)).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts despite the O(n) requirement without discussion; counts from every value (O(n^2)).
- **Good (3–4):** the set solution, possibly first counting from every value.
- **Great (5):** the run-start set solution with the amortized argument.

## Brute-force approach
Sort and scan for runs: O(n log n).

## Optimal approach
Hash set; extend runs only from values whose predecessor is missing. O(n).

## Edge cases a strong answer handles
Empty list; duplicates; negative values; one long run.

## Leveling bands
- **Entry:** sorting, or the set with a hint.
- **Mid:** the O(n) set solution unaided.
- **Senior:** all of Mid plus a union-find alternative.
