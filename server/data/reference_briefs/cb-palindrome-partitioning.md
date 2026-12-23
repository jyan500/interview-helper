# Reference brief — cb-palindrome-partitioning: "Split Into Palindromes"

## What this question is really testing
Can the candidate backtrack over cut positions, extending only with palindromic pieces, and speed up the palindrome checks.

## Concept anchors (demonstrated capability, not keywords)
- **Backtracks over the end of the next piece**, recursing only when the piece is a palindrome.
- **Precomputes palindromes** with a DP table to make checks O(1).
- **States O(n x 2^n)** in the worst case.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks only single letters or the whole string; produces invalid splits.
- **Good (3–4):** correct backtracking.
- **Great (5):** backtracking with the palindrome DP table.

## Brute-force approach
Try every set of cut positions: O(n x 2^n).

## Optimal approach
Backtracking with a precomputed palindrome table. O(n x 2^n) worst case.

## Edge cases a strong answer handles
All equal letters (2^(n-1) splits); a single letter; no repeated letters (one split).

## Leveling bands
- **Entry:** correct backtracking with help.
- **Mid:** backtracking unaided.
- **Senior:** all of Mid plus the DP table.
