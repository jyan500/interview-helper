# Reference brief — cb-combination-sum-iv: "Ordered Ways to Reach a Target"

## What this question is really testing
Can the candidate see that order matters, so the DP loops over totals outside and values inside (the opposite of counting combinations).

## Concept anchors (demonstrated capability, not keywords)
- **dp[t] = sum of dp[t - v] over values v**, with dp[0] = 1.
- **Explains the loop order**: totals outside counts orderings; values outside would count combinations (Coin Change II).
- **States O(target x n) time.**
- **Mentions the negative-number follow-up** (infinite sequences without a length limit).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts combinations instead of sequences; exponential recursion.
- **Good (3–4):** a correct DP with complexity.
- **Great (5):** the DP with the loop-order contrast explained.

## Brute-force approach
Recursively try every value as the next one: exponential.

## Optimal approach
Bottom-up DP over totals. O(target x n) time, O(target) space.

## Edge cases a strong answer handles
No sequence (0); target equal to a value; a value of 1.

## Leveling bands
- **Entry:** a memoized recursion.
- **Mid:** the bottom-up DP with the order explained.
- **Senior:** all of Mid plus the negative-values discussion.
