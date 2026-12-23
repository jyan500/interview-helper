# Reference brief — cb-matchsticks-to-square: "Make a Square From Sticks"

## What this question is really testing
Can the candidate write a pruned backtracking search assigning sticks to four sides.

## Concept anchors (demonstrated capability, not keywords)
- **Checks the total is divisible by 4** and no stick exceeds a side.
- **Places sticks largest first** into sides, backtracking on overflow.
- **Prunes symmetric choices** (skip sides with the same current length).
- **Discusses complexity** (O(4^n) worst case) and a bitmask DP alternative.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy filling; doesn't use every stick; no pruning, too slow at 15 sticks.
- **Good (3–4):** correct backtracking with the divisibility check.
- **Great (5):** backtracking with sorting and symmetry pruning, plus the bitmask DP alternative.

## Brute-force approach
Assign each stick to one of four sides in every way: O(4^n).

## Optimal approach
Backtracking, largest sticks first, skipping equal-length sides. Worst O(4^n), fast in practice.

## Edge cases a strong answer handles
Fewer than four sticks; a stick longer than a side; total not divisible by 4.

## Leveling bands
- **Entry:** correct backtracking with help on pruning.
- **Mid:** backtracking with pruning.
- **Senior:** all of Mid plus the bitmask DP.
