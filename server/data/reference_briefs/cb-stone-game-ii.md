# Reference brief — cb-stone-game-ii: "Taking Piles With a Growing Limit"

## What this question is really testing
Can the candidate define a game DP over (position, M) using suffix sums, where the mover's best is everything left minus the opponent's best.

## Concept anchors (demonstrated capability, not keywords)
- **State (i, M)**: the most stones the player to move can get from pile i on.
- **Uses suffix sums**: best(i, M) = max over X of suffix[i] - best(i + X, max(M, X)).
- **Base case**: if 2M covers the rest, take it all.
- **States O(n^3) time** (n^2 states, n choices).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy largest X; forgets to update M; simulates without memoization.
- **Good (3–4):** a correct memoized game DP.
- **Great (5):** the suffix-sum formulation with the base case explained.

## Brute-force approach
Recursive minimax without memoization: exponential.

## Optimal approach
Memoized DP over (i, M) with suffix sums. O(n^3).

## Edge cases a strong answer handles
One pile; 2M covering everything; all equal piles.

## Leveling bands
- **Entry:** a memoized DP with heavy guidance.
- **Mid:** the DP with hints on the state.
- **Senior:** the suffix-sum DP unaided.
