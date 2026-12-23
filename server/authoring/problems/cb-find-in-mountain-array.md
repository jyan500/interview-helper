# Reference brief — cb-find-in-mountain-array: "Find a Value in a Mountain"

## What this question is really testing
Can the candidate chain three binary searches (peak, ascending side, descending side) within a strict call budget.

## Concept anchors (demonstrated capability, not keywords)
- **Finds the peak** by comparing get(mid) with get(mid + 1).
- **Searches the ascending side first** (for the smallest index), then the descending side with the comparison reversed.
- **Counts calls**: about 3 log2(10^4) ~ 42, under the 100 limit.
- **Avoids repeated get calls** for the same index where it matters.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a linear scan (exceeds the call limit); searches the descending side first and returns a larger index.
- **Good (3–4):** three correct binary searches.
- **Great (5):** the three searches with the call-count reasoning and the smallest-index rule.

## Brute-force approach
Read every value: O(n) calls, over the limit.

## Optimal approach
Binary search for the peak, then each side. O(log n) calls.

## Edge cases a strong answer handles
Target at the peak; target on both sides; target missing; the smallest mountain (length 3).

## Leveling bands
- **Entry:** the idea with heavy hints.
- **Mid:** the three searches with hints.
- **Senior:** all three searches unaided with the call budget.
