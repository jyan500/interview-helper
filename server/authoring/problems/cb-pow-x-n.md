# Reference brief — cb-pow-x-n: "Raise to a Power"

## What this question is really testing
Can the candidate implement fast exponentiation by squaring and handle negative exponents.

## Concept anchors (demonstrated capability, not keywords)
- **Squares the base and halves the exponent**, multiplying in the base when the bit is set.
- **Handles negative n** with 1 / x^|n|, and the overflow of -2^31 when negated in fixed-width types.
- **States O(log |n|) multiplications.**
- **Iterative or recursive.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** multiplies |n| times (times out for 2^31); mishandles negative n.
- **Good (3–4):** a correct recursive or iterative fast power.
- **Great (5):** the iterative version with the negative and -2^31 edge cases explained.

## Brute-force approach
Multiply x by itself |n| times: O(|n|).

## Optimal approach
Exponentiation by squaring. O(log |n|).

## Edge cases a strong answer handles
n = 0 (1); negative n; x = 1 or -1 with huge n; n = -2^31.

## Leveling bands
- **Entry:** a correct power with a hint toward squaring.
- **Mid:** fast exponentiation unaided.
- **Senior:** all of Mid with the overflow edge case.
