# Reference brief — cb-longest-palindromic-substring: "Longest Palindrome Inside a String"

## What this question is really testing
Can the candidate expand around every center (odd and even) for O(n^2) time and O(1) space.

## Concept anchors (demonstrated capability, not keywords)
- **Expands around 2n - 1 centers**, covering odd and even lengths.
- **Tracks the best start and length**, applying the earliest-start tie rule.
- **States O(n^2) time, O(1) space**; may mention the O(n^2)-space DP and Manacher's O(n).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks every substring for O(n^3); handles only odd lengths.
- **Good (3–4):** expand-around-center or DP, correct, with complexity.
- **Great (5):** expand-around-center with both parities and the tie rule, plus Manacher's mentioned.

## Brute-force approach
Check every substring from longest to shortest: O(n^3).

## Optimal approach
Expand around each of the 2n - 1 centers. O(n^2) time, O(1) space.

## Edge cases a strong answer handles
A single character; all equal characters; even-length palindromes; no repeat at all.

## Leveling bands
- **Entry:** a correct O(n^2) solution with help on even lengths.
- **Mid:** expand-around-center unaided.
- **Senior:** all of Mid plus Manacher's idea.
