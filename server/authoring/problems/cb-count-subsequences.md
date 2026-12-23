# Reference brief — cb-count-subsequences: "Count Subsequences Equal to a Word"

## What this question is really testing
Can the candidate set up a counting DP over prefixes of both strings and reduce it to one row.

## Concept anchors (demonstrated capability, not keywords)
- **dp[i][j] = ways the first i letters of s form the first j of t**: skip s[i], plus use it when it matches t[j].
- **dp[i][0] = 1** (the empty subsequence).
- **One row updated from right to left.** O(m x n) time, O(n) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts distinct strings instead of positions; exponential enumeration.
- **Good (3–4):** a correct 2-D DP.
- **Great (5):** the 1-row DP with the update direction explained.

## Brute-force approach
Enumerate every choice of positions: exponential.

## Optimal approach
Counting DP in one row, right to left. O(m x n) time, O(n) space.

## Edge cases a strong answer handles
t longer than s (0); t equal to s (1); repeated letters.

## Leveling bands
- **Entry:** (rarely asked) a memoized recursion with help.
- **Mid:** the 2-D DP with hints.
- **Senior:** the 1-row DP unaided.
