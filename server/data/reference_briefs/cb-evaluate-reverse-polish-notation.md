# Reference brief — cb-evaluate-reverse-polish-notation: "Evaluate a Postfix Expression"

## What this question is really testing
Can the candidate evaluate postfix with a stack, keep operand order straight for - and /, and implement truncation toward zero correctly in their language.

## Concept anchors (demonstrated capability, not keywords)
- **Pushes numbers and applies each operator to the top two**, pushing the result.
- **Pops the right operand first** so subtraction and division use the right order.
- **Truncates toward zero**, aware that floor division differs for negatives in some languages (Python's //).
- **States O(n) time and O(n) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** evaluates left to right like infix; swaps operands; floor division giving -2 instead of -1 for -3 / 2.
- **Good (3–4):** a correct stack evaluator with complexity.
- **Great (5):** the stack evaluator with operand order and truncation explained and tested on a negative division.

## Brute-force approach
Recursively evaluate from the last token (the root operator).

## Optimal approach
One pass with an operand stack. O(n) time, O(n) space.

## Edge cases a strong answer handles
A single number; negative numbers as tokens ('-3' is a number, '-' an operator); division of negatives.

## Leveling bands
- **Entry:** a working stack evaluator.
- **Mid:** the evaluator unaided with truncation right.
- **Senior:** all of Mid, and how to extend to infix input (shunting-yard).
