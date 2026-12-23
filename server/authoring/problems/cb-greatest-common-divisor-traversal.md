# Reference brief — cb-greatest-common-divisor-traversal: "Moving by Common Divisors"

## What this question is really testing
Can the candidate avoid comparing all pairs by linking positions through their prime factors with union-find.

## Concept anchors (demonstrated capability, not keywords)
- **Factorizes each value** (trial division or a sieve of smallest prime factors).
- **Unions each position with the first position seen for each of its primes.**
- **Checks for a single component**, handling 1s (which connect to nothing) and length 1.
- **States O(n sqrt V)** or O(n log V) with a sieve.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks gcd for every pair (O(n^2)); forgets that a 1 can't connect.
- **Good (3–4):** a correct pairwise or factor-based union-find.
- **Great (5):** the prime-factor union-find with a sieve and the edge cases.

## Brute-force approach
Graph search testing gcd between every pair: O(n^2 log V).

## Optimal approach
Union-find through prime factors. O(n sqrt V), or O(n log V) with a sieve.

## Edge cases a strong answer handles
A single number (true); a 1 among others (false); all equal primes.

## Leveling bands
- **Entry:** (rarely asked) the pairwise search.
- **Mid:** the factor-based union-find with hints.
- **Senior:** the factor-based union-find unaided.
