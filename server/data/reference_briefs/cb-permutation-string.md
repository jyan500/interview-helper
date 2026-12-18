# Reference brief — cb-permutation-string: "Rearrangement Inside a String"

## What this question is really testing
Can the candidate use a fixed-size sliding window with letter counts, updating the counts in O(1) as the window moves.

## Concept anchors (demonstrated capability, not keywords)
- **Fixes the window size to len(s1)** and compares letter counts.
- **Updates counts incrementally** (add the entering letter, remove the leaving one).
- **Compares in O(26) per step**, or tracks a 'matches' counter for O(1).
- **States O(n) time and O(1) space**, and handles s1 longer than s2.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** generates all permutations of s1; sorts every window without noting the cost; variable-size windows that miscount.
- **Good (3–4):** a fixed window with count arrays, correct, complexity stated.
- **Great (5):** the fixed window with the matches counter (O(1) per step) and edge cases.

## Brute-force approach
Sort each window of length len(s1) and compare: O(n x m log m).

## Optimal approach
Fixed-size sliding window with two 26-count arrays. O(26 x n) or O(n) with a matches counter.

## Edge cases a strong answer handles
s1 longer than s2 (false); s1 of length 1; the match at the very start or end.

## Leveling bands
- **Entry:** the sliding window with counts after a hint.
- **Mid:** the window unaided.
- **Senior:** all of Mid with the O(1) matches counter and the 'find all positions' variant.
