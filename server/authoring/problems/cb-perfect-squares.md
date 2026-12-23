# Reference brief — cb-perfect-squares: "Fewest Square Numbers"

## What this question is really testing
Can the candidate set up an unbounded 'fewest items' DP (like coin change with squares), or a BFS over remainders.

## Concept anchors (demonstrated capability, not keywords)
- **dp[t] = 1 + min dp[t - s^2]** over squares up to t.
- **Or BFS** from n subtracting squares; the first time 0 is reached gives the answer.
- **States O(n sqrt n) time.**
- **Mentions Lagrange's four-square theorem** (the answer is at most 4) as a stretch.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy largest square first (fails on 12: 9 + 1 + 1 + 1 versus 4 + 4 + 4).
- **Good (3–4):** a correct DP or BFS with complexity.
- **Great (5):** the DP with the greedy counterexample and the at-most-4 fact.

## Brute-force approach
BFS over remainders: O(n sqrt n).

## Optimal approach
DP over totals with square steps. O(n sqrt n) time, O(n) space.

## Edge cases a strong answer handles
Perfect squares (1); n = 12 (greedy fails); n = 7 (needs 4).

## Leveling bands
- **Entry:** a DP with a hint.
- **Mid:** the DP or BFS unaided.
- **Senior:** all of Mid plus the number-theory shortcut.
