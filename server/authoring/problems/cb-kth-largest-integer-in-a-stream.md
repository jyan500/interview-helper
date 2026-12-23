# Reference brief — cb-kth-largest-integer-in-a-stream: "K-th Largest in a Stream"

## What this question is really testing
Can the candidate keep only the k largest values in a min-heap so the answer is always its top.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a min-heap of size k**: push, then pop if it grows past k; the top is the answer.
- **Explains why a min-heap** (not a max-heap) of the k largest works.
- **States O(log k) per add** and O(n log k) to initialize; counts duplicates separately.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** re-sorts on every add; keeps every value in a max-heap.
- **Good (3–4):** the size-k min-heap with complexity.
- **Great (5):** the min-heap with the reasoning and the initialization cost.

## Brute-force approach
Keep all values and sort on every add: O(n log n) per add.

## Optimal approach
Min-heap capped at k values. O(log k) per add, O(k) space.

## Edge cases a strong answer handles
k = 1; fewer than k initial values; duplicates; negative values.

## Leveling bands
- **Entry:** a correct but slower solution, or the heap with a hint.
- **Mid:** the size-k min-heap unaided.
- **Senior:** all of Mid plus the trade-offs against a balanced tree.
