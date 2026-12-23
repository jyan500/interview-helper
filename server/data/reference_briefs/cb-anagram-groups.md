# Reference brief — cb-anagram-groups: "Group Rearranged Words"

## What this question is really testing
Can the candidate choose a canonical key for 'same letters' so grouping becomes a single hash-map pass.

## Concept anchors (demonstrated capability, not keywords)
- **Picks a key every rearrangement shares**: the sorted string, or a 26-count tuple.
- **Groups with a map from key to list** in one pass.
- **Compares the key costs**: O(k log k) to sort each word versus O(k) to count.
- **Handles duplicates and the empty string.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares every pair of words; or uses a key that collides (sum of letter codes).
- **Good (3–4):** sorted-string keys in a hash map, complexity stated.
- **Great (5):** count-tuple keys with the O(n x k) bound and an explanation of why the key is canonical.

## Brute-force approach
Compare each word with a representative of every group: O(n^2 x k log k).

## Optimal approach
Map each word to its letter-count tuple (or sorted letters) and group. O(n x k) time with counts.

## Edge cases a strong answer handles
Empty strings; duplicate words; all words in one group; no two words grouped.

## Leveling bands
- **Entry:** a correct hash-map solution with sorted keys.
- **Mid:** the hash map unaided with complexity.
- **Senior:** all of Mid with count keys and the key-collision pitfalls.
