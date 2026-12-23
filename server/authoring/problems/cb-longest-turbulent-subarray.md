# Reference brief — cb-longest-turbulent-subarray: "Longest Zigzag Subarray"

## What this question is really testing
Can the candidate track the longest run ending here in each direction, or slide a window that resets on a failed alternation.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps two lengths**: longest turbulent run ending here with an up step, and with a down step.
- **Resets on equal neighbors.**
- **Or slides a window**, restarting where the alternation breaks.
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts sign changes globally; treats equal neighbors as valid.
- **Good (3–4):** a correct sliding window or two-length DP.
- **Great (5):** the DP with resets on equals, traced on an example.

## Brute-force approach
Check every subarray: O(n^2) to O(n^3).

## Optimal approach
Two running lengths (up and down). O(n) time, O(1) space.

## Edge cases a strong answer handles
All equal (1); a single element; strictly increasing (2).

## Leveling bands
- **Entry:** a correct solution with help.
- **Mid:** the O(n) solution unaided.
- **Senior:** all of Mid quickly.
