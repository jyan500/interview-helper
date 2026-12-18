# Reference brief — cb-buy-and-sell-crypto: "Best Single Trade"

## What this question is really testing
Can the candidate see that the best sale on each day uses the lowest price seen so far, collapsing a pairwise search into one pass.

## Concept anchors (demonstrated capability, not keywords)
- **Tracks the minimum price so far** and the best profit, in one pass.
- **Explains why** the best buy for a given sell day is the cheapest earlier day.
- **Returns 0 when prices only fall**, never a negative profit.
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** takes the overall minimum and maximum regardless of order; or allows selling before buying.
- **Good (3–4):** the one-pass minimum tracker with complexity stated.
- **Great (5):** the one-pass solution with the reason it's correct, edge cases, and a connection to maximum subarray on daily differences.

## Brute-force approach
Try every buy and later sell day: O(n^2).

## Optimal approach
One pass keeping the lowest price so far and the best profit. O(n) time, O(1) space.

## Edge cases a strong answer handles
One day (0); falling prices (0); the minimum appearing after the maximum.

## Leveling bands
- **Entry:** the one-pass solution, perhaps after the brute force.
- **Mid:** the one-pass solution unaided with the reasoning.
- **Senior:** all of Mid, plus the variants (many trades, a cooldown, or k trades) and how the approach changes.
