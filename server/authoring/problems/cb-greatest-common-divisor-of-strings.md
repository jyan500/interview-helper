# Reference brief — cb-greatest-common-divisor-of-strings: "Longest String Dividing Both"

## What this question is really testing
Can the candidate connect repeated strings to the gcd of their lengths, and know the s1 + s2 == s2 + s1 test.

## Concept anchors (demonstrated capability, not keywords)
- **Tries candidate lengths** from the longest down, checking both strings, as a correct start.
- **Uses the gcd of the lengths**, and explains why only that length can work.
- **Knows the s1 + s2 == s2 + s1 check** for whether any common divisor exists.
- **States complexity**: O(m + n) for the gcd approach.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** takes the common prefix; checks only lengths, not contents.
- **Good (3–4):** a correct candidate-length search with complexity.
- **Great (5):** the gcd solution with the concatenation test explained.

## Brute-force approach
Try each prefix length that divides both lengths, longest first: O(min(m, n) x (m + n)).

## Optimal approach
If s1 + s2 == s2 + s1, the answer is the prefix of length gcd(m, n). O(m + n).

## Edge cases a strong answer handles
Equal strings; one string a repeat of the other; no common divisor.

## Leveling bands
- **Entry:** a correct search.
- **Mid:** the search or the gcd idea with a hint.
- **Senior:** the gcd solution with the concatenation proof.
