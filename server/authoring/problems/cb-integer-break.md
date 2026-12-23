# Reference brief — cb-integer-break: "Best Product of a Split Number"

## What this question is really testing
Can the candidate write the DP (choose a first part, keep or split the rest), and spot the math: use as many 3s as possible.

## Concept anchors (demonstrated capability, not keywords)
- **DP**: best[t] = max over parts p of p x max(t - p, best[t - p]).
- **Handles 'at least two parts'** (best[t] vs keeping t whole).
- **Finds the 3s pattern** (with a 4 instead of 3 + 1) and explains why.
- **States O(n^2) for the DP, O(1) for the formula.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** always splits in half; forgets the at-least-two rule for small n.
- **Good (3–4):** a correct DP.
- **Great (5):** the DP plus the 3s argument.

## Brute-force approach
Recursively try every first part: exponential.

## Optimal approach
DP over n (O(n^2)), or the closed form using 3s. O(1).

## Edge cases a strong answer handles
n = 2 (1); n = 3 (2); n = 4 (4).

## Leveling bands
- **Entry:** a correct DP with help on the split rule.
- **Mid:** the DP unaided.
- **Senior:** the closed form with a proof sketch.
