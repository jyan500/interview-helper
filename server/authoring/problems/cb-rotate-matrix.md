# Reference brief — cb-rotate-matrix: "Rotate a Square Matrix"

## What this question is really testing
Can the candidate rotate in place, either by transposing then reversing rows, or by rotating four cells at a time layer by layer.

## Concept anchors (demonstrated capability, not keywords)
- **Transpose, then reverse each row** (clockwise).
- **Or rotates groups of four cells** ring by ring with careful indices.
- **Uses O(1) extra space**; states O(n^2) time.
- **Knows the counter-clockwise variant** (reverse rows first, or reverse columns after).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** allocates a new matrix despite the in-place rule; rotates the wrong direction.
- **Good (3–4):** a correct in-place rotation.
- **Great (5):** transpose-and-reverse explained, plus the four-cell method.

## Brute-force approach
Build a rotated copy: O(n^2) extra space.

## Optimal approach
Transpose in place, then reverse each row. O(n^2) time, O(1) space.

## Edge cases a strong answer handles
1 by 1; 2 by 2; odd sizes with a center cell.

## Leveling bands
- **Entry:** a correct rotation, maybe with a copy.
- **Mid:** in-place transpose-and-reverse.
- **Senior:** all of Mid plus the four-cell method.
