# Reference brief — cb-is-palindrome: "Palindrome After Cleanup"

## What this question is really testing
Can the candidate compare from both ends with two pointers while skipping characters, avoiding a cleaned copy of the string.

## Concept anchors (demonstrated capability, not keywords)
- **Two pointers moving inward**, skipping non-alphanumeric characters on each side.
- **Compares case-insensitively.**
- **States O(n) time and O(1) extra space**, versus O(n) space for building a cleaned copy.
- **Handles a string with no letters or digits** (true).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** reverses the raw string without cleaning; or doesn't lowercase.
- **Good (3–4):** builds a cleaned string and compares it with its reverse, complexity stated.
- **Great (5):** the two-pointer, O(1)-space version with skipping logic that can't run past the other pointer.

## Brute-force approach
Build the cleaned lowercase string and compare with its reverse: O(n) time, O(n) space.

## Optimal approach
Two pointers from both ends, skipping non-alphanumerics, comparing lowercase. O(n) time, O(1) space.

## Edge cases a strong answer handles
Only punctuation or spaces (true); a single character; digits mixed with letters.

## Leveling bands
- **Entry:** either approach, correct.
- **Mid:** the two-pointer approach unaided.
- **Senior:** all of Mid quickly; may discuss Unicode letters.
