# Reference brief — cb-climbing-stairs: "Ways Up the Staircase"

## What this question is really testing
Can the candidate spot that the count for n is built from the counts for n-1 and n-2 (the last move is 1 or 2 steps), and turn a naive recursion into a linear computation.

## Concept anchors (demonstrated capability, not keywords)
- **Finds the recurrence by reasoning about the last move**, not by recognizing Fibonacci from memory.
- **Explains why plain recursion is exponential** (the same subproblems recomputed) and fixes it with memoization or a bottom-up loop.
- **Reduces space to two variables** and states O(n) time, O(1) space.
- **Gets the base cases right** (n = 1 and n = 2, or ways(0) = 1).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** lists a few small cases without a rule; or writes the exponential recursion and calls it fine for n = 45.
- **Good (3–4):** the recurrence with memoization or a table, correct base cases, O(n) time stated.
- **Great (5):** derives the recurrence from the last move, gives the O(1)-space loop, and can explain why the naive recursion is exponential.

## Brute-force approach
Recursively try a 1-step and a 2-step move from each position: O(2^n) time, O(n) stack.

## Optimal approach
Bottom-up: ways(i) = ways(i-1) + ways(i-2), keeping only the last two values. O(n) time, O(1) space.

## Edge cases a strong answer handles
n = 1 (one way); n = 2; the largest n (the answer still fits in a 32-bit integer at n = 45).

## Leveling bands
- **Entry:** reaches the memoized or bottom-up version, possibly with a hint about repeated work.
- **Mid:** the O(1)-space loop unaided, with complexity and base cases correct.
- **Senior:** all of Mid quickly; may generalize (any set of step sizes) or mention the matrix-power O(log n) method.
