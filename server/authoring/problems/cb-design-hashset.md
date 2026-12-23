# Reference brief — cb-design-hashset: "Design a Set of Integers"

## What this question is really testing
Can the candidate implement hashing from scratch: an array of buckets, a hash function, and collision handling.

## Concept anchors (demonstrated capability, not keywords)
- **Uses an array of buckets** indexed by a hash (key mod a prime) with chaining or open addressing.
- **Handles collisions** and duplicate adds.
- **Discusses load factor and resizing**, and the trade-off against a huge boolean array for small key ranges.
- **States average O(1)** per operation and the worst case.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a plain list with O(n) operations and no hashing; uses the built-in set.
- **Good (3–4):** a correct bucket-and-chaining design with complexity.
- **Great (5):** the design plus resizing, the choice of bucket count, and the boolean-array alternative.

## Brute-force approach
A list of stored keys, scanned on every call: O(n) per operation.

## Optimal approach
Hash buckets with chaining. Average O(1) per call, O(n) worst case.

## Edge cases a strong answer handles
Removing a missing key; adding twice; keys that collide.

## Leveling bands
- **Entry:** a working design, possibly a direct-address array.
- **Mid:** buckets with collisions handled.
- **Senior:** all of Mid plus resizing and load-factor reasoning.
