# Reference brief — cb-plus-one: "Add One to a Digit List"

## What this question is really testing
Can the candidate handle carrying from the last digit, including the all-nines case, without converting to a (possibly overflowing) integer.

## Concept anchors (demonstrated capability, not keywords)
- **Walks from the last digit**, setting 9s to 0 and stopping at the first digit below 9.
- **Prepends a 1** when every digit was 9.
- **Avoids converting to an integer**, since 100 digits overflow fixed-width types.
- **States O(n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** converts to an integer (overflows in most languages); mishandles all nines.
- **Good (3–4):** a correct carry loop.
- **Great (5):** the carry loop with the early return and the all-nines case explained.

## Brute-force approach
Convert to a big integer, add one, convert back.

## Optimal approach
Carry from the end, returning early. O(n) time, O(1) extra space except the all-nines case.

## Edge cases a strong answer handles
[9]; all nines; [0]; a 9 in the middle.

## Leveling bands
- **Entry:** a correct loop.
- **Mid:** the loop with edge cases.
- **Senior:** all of Mid quickly.
