# Reference brief — cb-baseball-game: "Score Keeper"

## What this question is really testing
Can the candidate pick a stack for 'look at and undo the most recent entries' and implement each rule exactly.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps the scores on a stack** and applies each operation to its top.
- **Implements every rule exactly**, including '+' using the two most recent and 'C' removing.
- **Parses negative integers** as scores, not operators.
- **States O(n) time and space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** keeps only a running sum, so 'C' and '+' can't be applied; mis-parses negatives.
- **Good (3–4):** a correct stack simulation with complexity.
- **Great (5):** a clean stack simulation traced on the example, with negative numbers handled.

## Brute-force approach
Simulate with any list that supports removing the last score.

## Optimal approach
A stack of scores; sum at the end. O(n) time, O(n) space.

## Edge cases a strong answer handles
Negative scores; 'C' removing everything; '+' right after a 'C'.

## Leveling bands
- **Entry:** a correct simulation.
- **Mid:** the stack solution with all rules and negatives.
- **Senior:** trivially correct; may keep a running total to avoid the final sum.
