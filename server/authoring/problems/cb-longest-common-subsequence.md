# Reference brief — cb-longest-common-subsequence: "Longest Shared Subsequence"

## What this question is really testing
Can the candidate set up a classic two-sequence DP: a state over prefixes of both strings, a transition on match versus mismatch, and a space reduction.

## Concept anchors (demonstrated capability, not keywords)
- **Defines dp[i][j] for the prefixes a[:i] and b[:j]**, with a match extending dp[i-1][j-1] and a mismatch taking max(dp[i-1][j], dp[i][j-1]).
- **Distinguishes subsequence from substring.**
- **States O(n x m) time**, and reduces space to O(min(n, m)) with rolling rows.
- **Can reconstruct the subsequence** by walking back through the table, if asked.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** confuses it with longest common substring; greedy matching of characters in order.
- **Good (3–4):** the 2D DP, correct, with complexity stated.
- **Great (5):** the DP with the rolling-row space reduction and an explanation of the transition.

## Brute-force approach
Try every subsequence of one string against the other: O(2^n x m).

## Optimal approach
2D DP over prefix pairs; keep two rows. O(n x m) time, O(min(n, m)) space.

## Edge cases a strong answer handles
No common character (0); identical strings; one string inside the other.

## Leveling bands
- **Entry:** the 2D DP, possibly after defining the state with help.
- **Mid:** the DP unaided with complexity.
- **Senior:** all of Mid plus the space reduction and reconstruction; relates it to edit distance or diff tools.
