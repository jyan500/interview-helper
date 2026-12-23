# Reference brief — cb-stone-game: "Taking Piles From Either End"

## What this question is really testing
Can the candidate model a two-player optimal game with a DP on the score difference, and notice the math shortcut for this version.

## Concept anchors (demonstrated capability, not keywords)
- **DP on intervals**: best difference = max(take left - best(rest), take right - best(rest)).
- **Explains minimax via differences** (the opponent's best is subtracted).
- **Spots the shortcut**: with an even count, Alice can take all even-index or all odd-index piles, and the totals differ, so she always wins.
- **States O(n^2) for the DP, O(1) for the shortcut.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy take-the-larger-end; simulates only one line of play.
- **Good (3–4):** a correct interval DP.
- **Great (5):** the DP plus the parity argument for the shortcut.

## Brute-force approach
Minimax recursion with memoization over (i, j): O(n^2).

## Optimal approach
Interval DP on score difference (O(n^2)), or return true by the parity argument.

## Edge cases a strong answer handles
Two piles; equal-looking ends; large values in the middle.

## Leveling bands
- **Entry:** a memoized minimax with help.
- **Mid:** the interval DP unaided.
- **Senior:** all of Mid plus the parity proof.
