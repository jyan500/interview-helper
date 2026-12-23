# Reference brief — cb-rotate-array: "Rotate a List"

## What this question is really testing
Can the candidate rotate in place with O(1) memory, using the three-reversal trick or cycle replacement.

## Concept anchors (demonstrated capability, not keywords)
- **Reduces k modulo n.**
- **Three reversals**: reverse all, reverse the first k, reverse the rest.
- **Or cyclic replacements**, handling cycles when gcd(n, k) > 1.
- **States O(n) time, O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** moves one step k times (O(n x k)); forgets k modulo n.
- **Good (3–4):** an extra-array solution, or the reversal trick.
- **Great (5):** the reversal trick with a reason it works, plus the k mod n case.

## Brute-force approach
Rotate one step at a time: O(n x k).

## Optimal approach
Three reversals. O(n) time, O(1) space.

## Edge cases a strong answer handles
k = 0; k a multiple of n; k larger than n.

## Leveling bands
- **Entry:** an extra-array rotation.
- **Mid:** the reversal trick unaided.
- **Senior:** all of Mid plus cyclic replacement.
