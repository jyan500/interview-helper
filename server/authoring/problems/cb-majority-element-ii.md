# Reference brief — cb-majority-element-ii: "Values Appearing Over a Third"

## What this question is really testing
Can the candidate extend Boyer-Moore voting to two candidates and verify them with a second pass.

## Concept anchors (demonstrated capability, not keywords)
- **Notes at most two values** can exceed n / 3.
- **Runs voting with two candidates and two counters.**
- **Verifies candidates with a second pass** (voting only finds possibilities).
- **States O(n) time, O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns voting candidates without verifying; single-candidate voting.
- **Good (3–4):** a hash-map count, correct.
- **Great (5):** two-candidate voting with verification and the 'at most two' argument.

## Brute-force approach
Count every value with a hash map: O(n) space.

## Optimal approach
Two-candidate Boyer-Moore voting, then a verification pass. O(n) time, O(1) space.

## Edge cases a strong answer handles
No qualifying value; one qualifying value; all equal.

## Leveling bands
- **Entry:** a hash-map count.
- **Mid:** voting with a hint.
- **Senior:** voting unaided with the argument.
