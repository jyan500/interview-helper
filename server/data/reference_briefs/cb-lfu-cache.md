# Reference brief — cb-lfu-cache: "Least Frequently Used Cache"

## What this question is really testing
Can the candidate keep keys grouped by use count, each group in recency order, plus the current minimum count, so every operation is O(1).

## Concept anchors (demonstrated capability, not keywords)
- **Maps key -> (value, count)** and count -> keys in recency order (linked list or ordered map).
- **Tracks the minimum count**, resetting it to 1 on inserts and bumping it when its group empties.
- **Evicts the least recent key of the minimum-count group.**
- **Handles updates** as a use without eviction.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a heap with stale entries and no recency tie-break; O(n) scans to find the victim.
- **Good (3–4):** a correct design, maybe O(log n) with a heap of (count, time).
- **Great (5):** the O(1) count-bucket design with the minimum-count bookkeeping explained.

## Brute-force approach
Scan all keys for the (count, last use) minimum on eviction: O(n).

## Optimal approach
Count buckets with recency order plus a minimum-count pointer. O(1) per operation.

## Edge cases a strong answer handles
Capacity 1; updating an existing key; ties broken by recency.

## Leveling bands
- **Entry:** a working design with help.
- **Mid:** the O(log n) heap design, or buckets with hints.
- **Senior:** the O(1) bucket design unaided.
