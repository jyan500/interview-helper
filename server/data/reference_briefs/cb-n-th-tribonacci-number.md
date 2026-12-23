# Reference brief — cb-n-th-tribonacci-number: "Tribonacci Number"

## What this question is really testing
A warm-up DP: can the candidate avoid exponential recursion and keep only the last three terms.

## Concept anchors (demonstrated capability, not keywords)
- **Iterates with three variables**, or memoizes the recursion.
- **Explains why plain recursion is exponential.**
- **Handles n = 0, 1, 2.** States O(n) time, O(1) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** plain exponential recursion; wrong base cases.
- **Good (3–4):** a correct iterative solution.
- **Great (5):** the O(1)-space loop, base cases right, and the exponential pitfall explained.

## Brute-force approach
Recursive definition without memoization: exponential.

## Optimal approach
Iterate keeping the last three terms. O(n) time, O(1) space.

## Edge cases a strong answer handles
n = 0, 1, 2; the largest n.

## Leveling bands
- **Entry:** a correct loop.
- **Mid:** the loop with base cases.
- **Senior:** all of Mid quickly; may mention matrix exponentiation.
