# Reference brief — cb-partition-equal-subset-sum: "Split Into Two Equal Sums"

## What this question is really testing
Can the candidate reduce to subset sum (reach half the total) and solve it with a 0/1 knapsack DP.

## Concept anchors (demonstrated capability, not keywords)
- **Rejects odd totals** immediately.
- **Subset-sum DP to total / 2**: a boolean array updated from high to low per value (or a set).
- **Explains the reverse loop** (each value used at most once).
- **States O(n x total) time and O(total) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy splitting; tries every subset without improvement.
- **Good (3–4):** a correct subset-sum DP.
- **Great (5):** the 1-D DP with the reverse-iteration reasoning (or a bitset).

## Brute-force approach
Try every subset: O(2^n).

## Optimal approach
0/1 knapsack boolean DP up to total / 2. O(n x total) time, O(total) space.

## Edge cases a strong answer handles
Odd total; one value; a single value equal to half the total.

## Leveling bands
- **Entry:** a DP with a hint.
- **Mid:** the subset-sum DP unaided.
- **Senior:** all of Mid plus the bitset trick.
