# Reference brief — cb-regular-expression-matching: "Pattern Matching With . and *"

## What this question is really testing
Can the candidate set up the DP over (position in s, position in p), handling '*' as zero copies or one more copy.

## Concept anchors (demonstrated capability, not keywords)
- **dp[i][j]: s[i:] matches p[j:].**
- **For x*: skip it (dp[i][j + 2]) or, if the current character matches x, consume one character (dp[i + 1][j]).**
- **Otherwise match one character** (letter or '.').
- **States O(m x n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy matching of '*'; treats '*' as matching any string by itself.
- **Good (3–4):** a correct memoized recursion.
- **Great (5):** the bottom-up DP with every transition explained.

## Brute-force approach
Recursive matching without memoization: exponential.

## Optimal approach
DP over suffixes of s and p. O(m x n).

## Edge cases a strong answer handles
Patterns that match the empty string (a*b*); '.*'; a trailing x* that must match zero copies.

## Leveling bands
- **Entry:** (rarely asked) recursion with help.
- **Mid:** the memoized recursion with hints.
- **Senior:** the DP unaided.
