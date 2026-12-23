# Reference brief — cb-house-robber-ii: "Non-Adjacent Rewards in a Circle"

## What this question is really testing
Can the candidate break the circle into two line problems (without the first, or without the last).

## Concept anchors (demonstrated capability, not keywords)
- **Runs the line DP twice**: excluding the first task, and excluding the last.
- **Explains why** the first and last can't both be taken, so one of them is always excluded.
- **Handles a single task.** O(n) time, O(1) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** runs the line DP once and allows first and last together.
- **Good (3–4):** the two-pass solution with the single-task case.
- **Great (5):** the two-pass solution with a clear argument.

## Brute-force approach
Try every valid subset around the circle: O(2^n).

## Optimal approach
Line DP on nums[1:] and nums[:-1], take the larger. O(n).

## Edge cases a strong answer handles
One task; two tasks; first and last being the largest.

## Leveling bands
- **Entry:** the two-pass idea with a hint.
- **Mid:** the two passes unaided.
- **Senior:** all of Mid quickly.
