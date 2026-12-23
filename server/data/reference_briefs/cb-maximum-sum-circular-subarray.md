# Reference brief — cb-maximum-sum-circular-subarray: "Largest Sum in a Circular List"

## What this question is really testing
Can the candidate see that a wrapping subarray is the total minus a non-wrapping minimum subarray, and handle the all-negative case.

## Concept anchors (demonstrated capability, not keywords)
- **Runs Kadane for the maximum and for the minimum.**
- **Answer = max(best max, total - best min).**
- **Handles all-negative input** (total - min would be the empty subarray).
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** plain Kadane ignoring wraparound; doubling the array without limiting length.
- **Good (3–4):** a correct solution, maybe O(n^2) or with a deque on a doubled array.
- **Great (5):** the max/min Kadane trick with the all-negative case explained.

## Brute-force approach
Try every start and length around the circle: O(n^2).

## Optimal approach
Kadane for max and min sums; combine with the total. O(n) time, O(1) space.

## Edge cases a strong answer handles
All negative; all positive (the whole circle); a single element.

## Leveling bands
- **Entry:** a correct but slower solution.
- **Mid:** the max/min trick with a hint.
- **Senior:** the trick unaided with the edge case.
