# Reference brief — cb-longest-substring-without-duplicates: "Longest Run of Distinct Characters"

## What this question is really testing
Can the candidate maintain a sliding window with an invariant (no repeats inside) and move its left edge by jumping, not one step at a time.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a window of distinct characters** and grows it to the right.
- **On a repeat, moves the left edge past the earlier occurrence**, ignoring stale indices from before the window (the >= start check).
- **States O(n) time** and O(min(n, alphabet)) space.
- **Handles the empty string and all-same characters.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks every substring (O(n^3)); resets the window to the repeat's position instead of after it; lets the left edge move backwards.
- **Good (3–4):** a correct sliding window with a set (O(n) amortized), complexity stated.
- **Great (5):** the last-index map that jumps the left edge, with the stale-index check explained.

## Brute-force approach
Check every substring for distinct characters: O(n^2) to O(n^3).

## Optimal approach
Sliding window with a map of each character's last index; jump the left edge on repeats. O(n).

## Edge cases a strong answer handles
Empty string (0); all one character (1); all distinct (n); a repeat far before the window.

## Leveling bands
- **Entry:** a sliding window with a set, possibly after hints.
- **Mid:** the window unaided with the stale-index case.
- **Senior:** all of Mid quickly, and variants (at most k distinct).
