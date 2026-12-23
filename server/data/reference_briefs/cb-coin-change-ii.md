# Reference brief — cb-coin-change-ii: "Ways to Make an Amount"

## What this question is really testing
Can the candidate count combinations (not orderings) by looping over coins outside and amounts inside.

## Concept anchors (demonstrated capability, not keywords)
- **dp[a] += dp[a - coin]**, iterating coins in the outer loop.
- **Explains why the loop order prevents counting orderings** twice.
- **dp[0] = 1.** O(amount x coins) time, O(amount) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** loops amounts outside (counts orderings); misses amount 0.
- **Good (3–4):** a correct combination DP.
- **Great (5):** the DP with the loop-order reasoning contrasted with Combination Sum IV.

## Brute-force approach
Recursively choose how many of each coin: exponential.

## Optimal approach
1-D DP with coins in the outer loop. O(amount x coins).

## Edge cases a strong answer handles
Amount 0 (1); unreachable amounts (0); a single coin.

## Leveling bands
- **Entry:** a memoized recursion.
- **Mid:** the 1-D DP with the loop order explained.
- **Senior:** all of Mid quickly.
