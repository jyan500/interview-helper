# Reference brief — cb-edit-distance: "Edit Distance"

## What this question is really testing
Can the candidate derive the classic 2-D DP from the three operations and explain each transition.

## Concept anchors (demonstrated capability, not keywords)
- **dp[i][j] = cost to turn word1[:i] into word2[:j]**, with dp[i][0] = i and dp[0][j] = j.
- **Transitions**: equal letters copy dp[i-1][j-1]; otherwise 1 + min(delete, insert, replace).
- **Maps each neighbor to an operation** correctly.
- **Reduces to two rows.** O(m x n) time, O(n) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts differing positions; uses LCS without adjusting for replacements.
- **Good (3–4):** a correct 2-D DP with complexity.
- **Great (5):** the DP with each transition explained and the space reduction.

## Brute-force approach
Explore edits breadth-first: exponential.

## Optimal approach
2-D DP in two rows. O(m x n) time, O(n) space.

## Edge cases a strong answer handles
Empty strings; identical strings (0); completely different strings.

## Leveling bands
- **Entry:** a correct DP with help on transitions.
- **Mid:** the DP unaided.
- **Senior:** all of Mid plus reconstructing the operations.
