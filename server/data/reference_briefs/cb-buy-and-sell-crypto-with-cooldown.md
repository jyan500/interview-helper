# Reference brief — cb-buy-and-sell-crypto-with-cooldown: "Trading With a Cooldown"

## What this question is really testing
Can the candidate model trading as a small state machine (holding, just sold, resting) and write its DP transitions.

## Concept anchors (demonstrated capability, not keywords)
- **Defines states**: holding a share, sold today, resting (free to buy).
- **Transitions**: buy only from resting; selling moves to sold; sold moves to resting next day.
- **Compresses to three variables.** O(n) time, O(1) space.
- **Or memoizes (day, holding)** with a two-day jump after selling.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** the unlimited-trades greedy, ignoring the cooldown.
- **Good (3–4):** a correct state DP or memoized recursion.
- **Great (5):** the three-state machine explained and compressed.

## Brute-force approach
Memoized recursion over (day, holding). O(n).

## Optimal approach
Three-state DP. O(n) time, O(1) space.

## Edge cases a strong answer handles
One day; falling prices; a dip right after a sale.

## Leveling bands
- **Entry:** a memoized recursion with help.
- **Mid:** the state DP unaided.
- **Senior:** all of Mid plus the fee and k-transaction variants.
