# Reference brief — cb-time-based-key-value-store: "Time-Versioned Key-Value Store"

## What this question is really testing
Can the candidate store per-key timestamps in sorted order (free, since sets arrive in increasing time) and binary search for the latest one at or before a query time.

## Concept anchors (demonstrated capability, not keywords)
- **Appends (timestamp, value) per key**, relying on increasing timestamps to stay sorted.
- **Binary searches** for the last timestamp <= the query (upper bound minus one).
- **Returns an empty string** when the query is before the first timestamp or the key is unknown.
- **States O(1) set, O(log n) get.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** scans every timestamp on get; returns the latest value regardless of time.
- **Good (3–4):** a correct per-key list with binary search.
- **Great (5):** the design with the bisect boundary explained and edge cases.

## Brute-force approach
Scan all stored versions of the key on each get: O(n).

## Optimal approach
Per-key sorted lists with binary search. O(1) set, O(log n) get.

## Edge cases a strong answer handles
Query before the first set; an unknown key; query exactly at a timestamp.

## Leveling bands
- **Entry:** a correct but slower design.
- **Mid:** the binary-search design unaided.
- **Senior:** all of Mid plus what changes if timestamps arrive out of order.
