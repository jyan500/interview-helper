# Reference brief — cb-best-time-to-buy-and-sell-stock-ii: "Best Profit With Many Trades"

## What this question is really testing
Can the candidate see that with unlimited trades every price rise can be captured, and justify it.

## Concept anchors (demonstrated capability, not keywords)
- **Sums every positive day-to-day difference**, and explains why that equals the best set of trades.
- **Or uses a two-state DP** (holding / not holding).
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** buys at the global minimum and sells at the global maximum only.
- **Good (3–4):** the greedy or DP solution with complexity.
- **Great (5):** the greedy with a proof (a long rise is the sum of its daily rises) and the DP as a check.

## Brute-force approach
Explore buy/sell choices per day with memoization: O(n).

## Optimal approach
Add every positive difference between consecutive days. O(n) time, O(1) space.

## Edge cases a strong answer handles
One day; falling prices; flat prices.

## Leveling bands
- **Entry:** the greedy or DP with a hint.
- **Mid:** the greedy with its justification.
- **Senior:** all of Mid plus the cooldown, fee and k-trade variants.
