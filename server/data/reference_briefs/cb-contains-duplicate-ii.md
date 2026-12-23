# Reference brief — cb-contains-duplicate-ii: "Nearby Duplicate Values"

## What this question is really testing
Can the candidate keep only the information that matters within a distance k: either each value's last index, or a sliding window of the last k values.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps each value's most recent index** in a map and checks the distance, or keeps a set of the last k values and evicts as the window slides.
- **Explains why only the most recent index matters** (an older one is farther away).
- **States O(n) time and O(min(n, k)) space** for the window version.
- **Handles k = 0** (always false) and repeated values.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** the O(n^2) pair check only; or checks only adjacent elements.
- **Good (3–4):** a correct map or window solution with complexity stated.
- **Great (5):** the sliding-window set with eviction, the k = 0 case, and the space bound explained.

## Brute-force approach
Check every pair within distance k: O(n * k) or O(n^2).

## Optimal approach
One pass with a map of value to last index (or a set holding the last k values). O(n) time.

## Edge cases a strong answer handles
k = 0; k larger than the list; equal values exactly k apart (true) or k + 1 apart (false).

## Leveling bands
- **Entry:** a correct hash-map solution.
- **Mid:** the hash map or window unaided, with edge cases.
- **Senior:** all of Mid, with the O(k) window and the follow-up of values within a tolerance (buckets or a sorted set).
