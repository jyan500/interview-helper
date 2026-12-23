# Reference brief — cb-lru-cache: "Least Recently Used Cache"

## What this question is really testing
Can the candidate combine a hash map with a doubly linked list so lookups, recency updates and evictions are all O(1).

## Concept anchors (demonstrated capability, not keywords)
- **Hash map from key to list node** for O(1) lookup.
- **Doubly linked list in recency order**, with sentinel head and tail to avoid edge cases.
- **Moves a node to the front on get and put**, evicts from the back.
- **Knows the built-in ordered map shortcut** and can still implement the list.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a list scanned for recency (O(n)); forgets that get updates recency; evicts the wrong key.
- **Good (3–4):** a correct map plus doubly linked list.
- **Great (5):** the design with sentinels, every operation traced, and the ordered-map shortcut discussed.

## Brute-force approach
A list of keys in recency order, removing and appending on each use: O(n).

## Optimal approach
Hash map + doubly linked list. O(1) per operation.

## Edge cases a strong answer handles
Capacity 1; updating an existing key; getting a missing key; repeated gets.

## Leveling bands
- **Entry:** a working design with help on the list.
- **Mid:** the map plus list unaided.
- **Senior:** all of Mid plus concurrency or TTL follow-ups.
