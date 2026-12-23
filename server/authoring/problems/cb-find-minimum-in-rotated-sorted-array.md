# Reference brief — cb-find-minimum-in-rotated-sorted-array: "Smallest Value in a Rotated List"

## What this question is really testing
Can the candidate binary search for the rotation point by comparing the middle with the right end.

## Concept anchors (demonstrated capability, not keywords)
- **Compares nums[middle] with nums[high]**: if larger, the minimum is to the right.
- **Keeps the middle in range** when it could be the minimum (high = middle).
- **Handles the unrotated case** and one or two elements.
- **States O(log n).**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a linear scan; comparing with the left end and mishandling the unrotated case.
- **Good (3–4):** a correct binary search.
- **Great (5):** the search with its invariant explained, and why duplicates would break it.

## Brute-force approach
Take the minimum by scanning: O(n).

## Optimal approach
Binary search comparing the middle with the right end. O(log n).

## Edge cases a strong answer handles
No rotation; rotation by one; two elements.

## Leveling bands
- **Entry:** a correct binary search with help.
- **Mid:** the search unaided.
- **Senior:** all of Mid plus the duplicates variant.
