# Reference brief — cb-longest-repeating-substring-with-replacement: "Longest Same-Letter Run With Changes"

## What this question is really testing
Can the candidate keep a window valid by the rule 'window length minus its most common letter's count is at most k'.

## Concept anchors (demonstrated capability, not keywords)
- **States the validity rule**: changes needed = length - count of the most frequent letter.
- **Slides a window** with letter counts, shrinking from the left when it becomes invalid.
- **Explains why the max count needn't decrease** when shrinking (the answer only improves with a larger max).
- **States O(n) time** (O(26n) if recomputing the max).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** fixes the target letter in advance; checks every substring.
- **Good (3–4):** a correct sliding window, recomputing the max over 26 letters.
- **Great (5):** the window with the stale-maximum trick explained.

## Brute-force approach
Check every substring: O(n^2 x 26).

## Optimal approach
Sliding window with letter counts and the window's most frequent count. O(n).

## Edge cases a strong answer handles
k = 0; k equal to the length; all one letter.

## Leveling bands
- **Entry:** a sliding window with hints.
- **Mid:** a correct window unaided.
- **Senior:** all of Mid plus the stale-maximum argument.
