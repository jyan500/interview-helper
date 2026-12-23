# Reference brief — cb-reorganize-string: "Rearrange So No Neighbors Match"

## What this question is really testing
Can the candidate place the most frequent letters first while keeping equal letters apart, and know when it's impossible.

## Concept anchors (demonstrated capability, not keywords)
- **Impossible exactly when** some letter appears more than (n + 1) / 2 times.
- **Greedy with a max-heap**: take the most frequent letter that differs from the last one placed.
- **Or fills even positions first** with the most frequent letter, then the rest.
- **States O(n log k)** with the heap (k distinct letters).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts and hopes; tries all permutations; misses the impossibility condition.
- **Good (3–4):** a correct heap greedy with the impossible case.
- **Great (5):** the greedy with the (n + 1) / 2 bound explained, or the even-positions method.

## Brute-force approach
Try permutations until one works: factorial.

## Optimal approach
Max-heap greedy holding back the last letter used. O(n log k).

## Edge cases a strong answer handles
A single letter; impossible counts; all distinct letters.

## Leveling bands
- **Entry:** a correct greedy with help.
- **Mid:** the heap greedy unaided.
- **Senior:** all of Mid plus the even-index fill and the general k-distance variant.
