# Reference brief — cb-is-anagram: "Same Letters Check"

## What this question is really testing
Can the candidate compare two multisets of characters efficiently, choosing between sorting and counting and knowing what each costs.

## Concept anchors (demonstrated capability, not keywords)
- **Counts letters** with a map or a 26-slot array and compares the counts, or sorts both strings, and can say which is faster and why.
- **Checks lengths first** as a cheap early exit.
- **States complexity:** O(n) time with counting (O(1) extra space for a fixed alphabet), O(n log n) with sorting.
- **Knows what changes for Unicode input** (a map instead of a fixed array).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares only the sets of letters (ignoring counts), or checks each letter of t against s with no regard to how many times it appears.
- **Good (3–4):** a correct sort-based or count-based solution with complexity stated.
- **Great (5):** the counting solution with the length check, O(n)/O(1) reasoning, and the Unicode discussion.

## Brute-force approach
Sort both strings and compare: O(n log n) time.

## Optimal approach
Count each letter of s, subtract the letters of t, fail on any count going below zero (after a length check). O(n) time, O(1) space for 26 letters.

## Edge cases a strong answer handles
Different lengths; the same letters in different amounts ('aab' vs 'abb'); one-letter strings.

## Leveling bands
- **Entry:** either correct approach, with its complexity.
- **Mid:** the counting approach unaided, with the length check.
- **Senior:** all of Mid quickly, plus the Unicode or streaming variant.
