# Reference brief — cb-design-hashmap: "Design a Key-Value Map"

## What this question is really testing
Can the candidate implement a hash map from scratch, including updating existing keys and removing.

## Concept anchors (demonstrated capability, not keywords)
- **Buckets of key-value pairs** indexed by a hash of the key.
- **Updates in place** when the key already exists, rather than adding a duplicate.
- **Removes correctly** and returns -1 for missing keys.
- **Discusses load factor, resizing, and collision strategies.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** stores duplicates for repeated puts; linear scan of everything; uses the built-in map.
- **Good (3–4):** a correct bucketed design with complexity.
- **Great (5):** the design with resizing and a comparison of chaining versus open addressing.

## Brute-force approach
A list of pairs, scanned on every call: O(n).

## Optimal approach
Hash buckets with chaining. Average O(1) per call.

## Edge cases a strong answer handles
Overwriting a key; removing a missing key; colliding keys.

## Leveling bands
- **Entry:** a working design.
- **Mid:** buckets with update and remove handled.
- **Senior:** all of Mid plus resizing and open addressing.
