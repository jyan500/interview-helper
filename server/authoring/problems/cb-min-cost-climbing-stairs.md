# Reference brief — cb-min-cost-climbing-stairs: "Cheapest Climb Up the Stairs"

## What this question is really testing
Can the candidate define a small DP (cheapest cost to stand on stair i) with the right base cases and the right final answer.

## Concept anchors (demonstrated capability, not keywords)
- **Defines best(i) = cost[i] + min(best(i-1), best(i-2))** with both starting stairs as base cases.
- **Takes the answer as min(best(n-1), best(n-2))**, since the top can be reached from either.
- **Uses two variables** for O(1) space; states O(n) time.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns best(n-1) only; greedy cheapest-next-step choices.
- **Good (3–4):** a correct DP with complexity.
- **Great (5):** the O(1)-space DP with the base cases and final step explained.

## Brute-force approach
Recursively try both moves from each stair: O(2^n).

## Optimal approach
Bottom-up DP with two variables. O(n) time, O(1) space.

## Edge cases a strong answer handles
Two stairs; zero costs; a very expensive stair that must be skipped.

## Leveling bands
- **Entry:** a correct DP.
- **Mid:** the O(1)-space DP.
- **Senior:** all of Mid quickly.
