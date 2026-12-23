# Reference brief — cb-permutations-ii: "All Distinct Orderings"

## What this question is really testing
Can the candidate generate permutations without duplicates, by counting values or by sorting and skipping equal unused neighbors.

## Concept anchors (demonstrated capability, not keywords)
- **Backtracks over a count of each value**, so equal values are interchangeable.
- **Or sorts and skips** a value equal to the previous one when the previous isn't used.
- **States complexity** in terms of the number of distinct permutations.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** generates all n! and de-duplicates with a set, without acknowledging the cost.
- **Good (3–4):** a correct solution, possibly with a set.
- **Great (5):** the count-based backtracking or the skip rule, explained.

## Brute-force approach
All permutations, de-duplicated with a set: O(n x n!).

## Optimal approach
Backtracking over value counts. Output-bound.

## Edge cases a strong answer handles
All equal values (one ordering); all distinct; one value.

## Leveling bands
- **Entry:** a correct solution with a set.
- **Mid:** the count-based method unaided.
- **Senior:** all of Mid with the skip-rule explanation.
