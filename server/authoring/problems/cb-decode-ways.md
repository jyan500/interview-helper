# Reference brief — cb-decode-ways: "Ways to Decode Digits"

## What this question is really testing
Can the candidate set up a Fibonacci-like DP with careful handling of zeros.

## Concept anchors (demonstrated capability, not keywords)
- **dp[i] = ways to decode the first i digits**: add dp[i-1] if digit i is 1-9, and dp[i-2] if the last two digits form 10-26.
- **Handles zeros**: '0' can't stand alone and can't lead a two-digit number.
- **Compresses to two variables.** O(n) time, O(1) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** treats '0' as decodable; counts '06'; exponential recursion.
- **Good (3–4):** a correct DP with the zero rules.
- **Great (5):** the O(1)-space DP with every zero case traced.

## Brute-force approach
Recursively take one or two digits: exponential without memoization.

## Optimal approach
Bottom-up DP with two variables. O(n) time, O(1) space.

## Edge cases a strong answer handles
A leading zero (0); '10' and '20'; '30' (0); long runs of 1s and 2s.

## Leveling bands
- **Entry:** a correct DP with help on zeros.
- **Mid:** the DP unaided with the zero cases.
- **Senior:** all of Mid quickly, plus the '*' wildcard variant.
