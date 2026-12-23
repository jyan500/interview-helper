# Reference brief — cb-stone-game-iii: "Taking One to Three Stones"

## What this question is really testing
Can the candidate write a suffix DP on score difference for a two-player game, handling negative values.

## Concept anchors (demonstrated capability, not keywords)
- **dp[i] = best score difference for the player to move from stone i**: max over taking 1-3 of (sum taken - dp[next]).
- **Bottom-up from the end** in O(n) time, O(1) space with a rolling window.
- **Maps the sign of dp[0] to the winner**, including ties.
- **Handles negative stones** (taking more isn't always better).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy take-the-most-valuable; ignores the opponent's response.
- **Good (3–4):** a correct memoized minimax.
- **Great (5):** the bottom-up difference DP with O(1) space.

## Brute-force approach
Minimax recursion without memoization: exponential.

## Optimal approach
Suffix DP on score difference. O(n) time.

## Edge cases a strong answer handles
One stone; all negative; a tie.

## Leveling bands
- **Entry:** a memoized minimax with heavy guidance.
- **Mid:** the difference DP with hints.
- **Senior:** the DP unaided with the space reduction.
