# Reference brief — cb-multiply-strings: "Multiply Numbers Given as Strings"

## What this question is really testing
Can the candidate implement grade-school multiplication with a digit array indexed by position.

## Concept anchors (demonstrated capability, not keywords)
- **Multiplies every digit pair**, adding into position i + j + 1 of an m + n array, and carrying.
- **Strips leading zeros**, keeping '0' for a zero product.
- **Avoids converting to integers.**
- **States O(m x n) time**; may mention Karatsuba for very large inputs.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** converts to integers; adds partial products as strings inefficiently with errors.
- **Good (3–4):** a correct digit-array multiplication.
- **Great (5):** the position-indexed array with carries explained and zero handling.

## Brute-force approach
Add shifted partial products as strings: O(m x n) with more overhead.

## Optimal approach
Digit array of length m + n with carries. O(m x n).

## Edge cases a strong answer handles
A zero factor; '1'; long inputs; many carries (999 * 999).

## Leveling bands
- **Entry:** a correct multiplication with help.
- **Mid:** the digit-array method unaided.
- **Senior:** all of Mid plus Karatsuba's idea.
