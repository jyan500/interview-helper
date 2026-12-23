# Reference brief — cb-combinations-of-a-phone-number: "Phone Keypad Letter Combinations"

## What this question is really testing
Can the candidate generate a Cartesian product with backtracking or iterative building.

## Concept anchors (demonstrated capability, not keywords)
- **Backtracks digit by digit**, or builds the list iteratively by appending each letter to each prefix.
- **Handles the empty input** (empty list, not a list with one empty string).
- **States O(4^n x n).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns [''] for empty input; nested loops hard-coded to a fixed length.
- **Good (3–4):** a correct backtracking or iterative solution.
- **Great (5):** either method with the empty case and complexity.

## Brute-force approach
A library Cartesian product.

## Optimal approach
Backtracking or iterative building. O(4^n x n).

## Edge cases a strong answer handles
Empty input; digits 7 and 9 (four letters); one digit.

## Leveling bands
- **Entry:** a correct solution.
- **Mid:** backtracking unaided with the empty case.
- **Senior:** all of Mid quickly.
