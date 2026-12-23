# Reference brief — cb-interleaving-string: "Interleave Two Strings"

## What this question is really testing
Can the candidate see that greedy matching fails and set up a 2-D DP over how much of each string has been used.

## Concept anchors (demonstrated capability, not keywords)
- **dp[i][j]: the first i of s1 and j of s2 form the first i + j of s3.**
- **Transition**: from dp[i-1][j] if s1[i-1] matches, or dp[i][j-1] if s2[j-1] matches.
- **Checks the lengths first.** Reduces to one row. O(m x n) time.
- **Shows why greedy fails** when both strings could supply the next letter.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy matching; uses a set of letters; ignores the length check.
- **Good (3–4):** a correct memoized recursion or 2-D DP.
- **Great (5):** the 1-row DP with the greedy counterexample.

## Brute-force approach
Recursively take the next letter from either string: exponential.

## Optimal approach
2-D DP over (i, j), in one row. O(m x n) time, O(n) space.

## Edge cases a strong answer handles
Empty strings; length mismatch; both strings offering the same letter.

## Leveling bands
- **Entry:** memoized recursion with help.
- **Mid:** the DP unaided.
- **Senior:** all of Mid plus the space reduction.
