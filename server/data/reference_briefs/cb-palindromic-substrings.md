# Reference brief — cb-palindromic-substrings: "Count Palindromic Substrings"

## What this question is really testing
Can the candidate count palindromes by expanding around centers, counting one per successful expansion step.

## Concept anchors (demonstrated capability, not keywords)
- **Expands around each center**, adding one for every palindrome found while expanding.
- **Covers odd and even centers.**
- **States O(n^2) time and O(1) space**; may present the boolean DP table instead.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts distinct palindromes instead of all; misses even-length ones.
- **Good (3–4):** a correct expansion or DP solution.
- **Great (5):** expansion with the per-step counting explained.

## Brute-force approach
Check every substring: O(n^3).

## Optimal approach
Expand around each center, counting each expansion. O(n^2) time, O(1) space.

## Edge cases a strong answer handles
All equal letters (n(n+1)/2); a single letter; no repeated letters (n).

## Leveling bands
- **Entry:** a correct solution with help.
- **Mid:** expansion around centers unaided.
- **Senior:** all of Mid quickly.
