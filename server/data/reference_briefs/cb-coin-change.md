# Reference brief — cb-coin-change: "Fewest Coins for an Amount"

## What this question is really testing
Can the candidate see why greedy (largest coin first) fails and set up an unbounded-knapsack DP over amounts.

## Concept anchors (demonstrated capability, not keywords)
- **Shows greedy failing** with a counterexample (coins [1, 3, 4], amount 6: greedy uses 3 coins, the best is 2).
- **Defines dp[a] = fewest coins for amount a** with dp[0] = 0 and dp[a] = min(dp[a - c] + 1).
- **Marks unreachable amounts** and returns -1 correctly.
- **States O(amount x coins) time and O(amount) space**; may present it as BFS over amounts.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy only; or exponential recursion without memoization.
- **Good (3–4):** a correct bottom-up or memoized DP with complexity stated.
- **Great (5):** the DP with the greedy counterexample, unreachable handling, and the BFS view as an alternative.

## Brute-force approach
Recursively try every coin at each step: exponential.

## Optimal approach
Bottom-up DP over amounts 0..amount, each taking the minimum over coins. O(amount x coins) time, O(amount) space.

## Edge cases a strong answer handles
Amount 0 (0); unreachable amounts (-1); a single coin; coins larger than the amount.

## Leveling bands
- **Entry:** a memoized recursion or DP, possibly after seeing greedy fail.
- **Mid:** the bottom-up DP unaided with the -1 case.
- **Senior:** all of Mid, with the greedy counterexample ready and the count-the-ways variant contrasted.
