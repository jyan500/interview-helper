# Reference brief — cb-find-the-town-judge: "Find the Trusted Person"

## What this question is really testing
Can the candidate model the trust relation as a directed graph and see that in-degree and out-degree counts are enough, with no traversal.

## Concept anchors (demonstrated capability, not keywords)
- **Reads the conditions as degrees:** out-degree 0 and in-degree n - 1.
- **Uses one score array** (in minus out) or two count arrays in a single pass over the pairs.
- **Explains why at most one judge can exist.**
- **States O(n + trust) time and O(n) space**, and handles n = 1 with no pairs (person 1 is the judge).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** builds full adjacency and checks every person against every other; misses the 'trusts nobody' condition; wrong on n = 1.
- **Good (3–4):** a correct degree-counting solution with complexity stated.
- **Great (5):** the single score array, the uniqueness argument, and the n = 1 edge case unprompted.

## Brute-force approach
For each person, check every other person in a set of pairs: O(n^2).

## Optimal approach
Count in-degree minus out-degree per person; the judge is the person whose score is n - 1. O(n + trust) time, O(n) space.

## Edge cases a strong answer handles
n = 1 with no pairs (answer 1); a person trusted by all but who trusts someone; everyone trusting each other.

## Leveling bands
- **Entry:** a correct counting solution, possibly with two arrays.
- **Mid:** degree counting unaided with the n = 1 case.
- **Senior:** all of Mid, the single-score trick, and why the judge is unique.
