# Reference brief — cb-maximum-subarray: "Largest Subarray Sum"

## What this question is really testing
Can the candidate find Kadane's insight: the best subarray ending here either extends the previous one or starts fresh.

## Concept anchors (demonstrated capability, not keywords)
- **Defines the best sum ending at each index** and the max(value, previous + value) choice.
- **Tracks the overall best separately.**
- **Handles all-negative input** (the answer is the largest single value, not 0).
- **States O(n) time and O(1) space**; may mention divide and conquer at O(n log n).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns 0 for all-negative input; sums only positive values; O(n^3) without improvement.
- **Good (3–4):** Kadane's algorithm, correct, with complexity.
- **Great (5):** Kadane's derived as a DP, the all-negative case, and returning the subarray's bounds if asked.

## Brute-force approach
Sum every subarray: O(n^2) with running sums.

## Optimal approach
Kadane: running best-ending-here and overall best. O(n) time, O(1) space.

## Edge cases a strong answer handles
All negative; a single element; the best subarray being the whole list.

## Leveling bands
- **Entry:** Kadane's after the O(n^2) version, possibly with a hint.
- **Mid:** Kadane's unaided with the all-negative case.
- **Senior:** all of Mid, explaining it as DP, plus the circular variant.
