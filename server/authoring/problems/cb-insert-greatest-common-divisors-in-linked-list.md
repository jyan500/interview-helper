# Reference brief — cb-insert-greatest-common-divisors-in-linked-list: "Insert GCDs Between List Nodes"

## What this question is really testing
Can the candidate insert nodes while walking a list, and compute a gcd with Euclid's algorithm.

## Concept anchors (demonstrated capability, not keywords)
- **Walks the list**, inserting a new node after each node except the last.
- **Advances past the inserted node** so it isn't processed again.
- **Implements Euclid's gcd** (or uses the library and knows how it works).
- **States O(n log V) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** re-processes inserted nodes (infinite loop); computes gcd by trying every divisor without discussion.
- **Good (3–4):** a correct insertion with a gcd.
- **Great (5):** clean insertion with Euclid's algorithm explained.

## Brute-force approach
Build a new list, finding each gcd by trial division.

## Optimal approach
One pass inserting gcd nodes; Euclid's algorithm. O(n log V).

## Edge cases a strong answer handles
A single node; equal neighbors; coprime neighbors.

## Leveling bands
- **Entry:** a correct insertion.
- **Mid:** the insertion with Euclid's algorithm.
- **Senior:** all of Mid quickly.
