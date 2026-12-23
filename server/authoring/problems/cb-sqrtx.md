# Reference brief — cb-sqrtx: "Whole-Number Square Root"

## What this question is really testing
Can the candidate binary search over the answer (the largest r with r * r <= x) and handle the boundaries and overflow.

## Concept anchors (demonstrated capability, not keywords)
- **Searches r in [0, x]** for the largest r with r * r <= x.
- **Uses an upper-middle** (or an equivalent update) so the loop terminates.
- **Avoids overflow** (comparing r with x / r, or wider integers) in fixed-width languages.
- **States O(log x) time**; may mention Newton's method.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** increments from 0 up to the root (O(sqrt x)) with no improvement; float sqrt despite the rule.
- **Good (3–4):** a correct binary search with complexity.
- **Great (5):** a clean search with the termination detail, overflow handled, and Newton's method mentioned.

## Brute-force approach
Increase r while (r + 1)^2 <= x: O(sqrt x).

## Optimal approach
Binary search for the largest r with r^2 <= x. O(log x) time, O(1) space.

## Edge cases a strong answer handles
x = 0 and 1; perfect squares; the largest x (overflow risk).

## Leveling bands
- **Entry:** a correct linear or binary search.
- **Mid:** binary search with correct termination.
- **Senior:** all of Mid plus overflow handling and Newton's method.
