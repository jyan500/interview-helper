# Reference brief — cb-linked-list-cycle-detection: "Loop in a Linked List"

## What this question is really testing
Can the candidate detect a cycle with Floyd's slow and fast pointers, and explain why they must meet.

## Concept anchors (demonstrated capability, not keywords)
- **Uses a visited set** as a correct O(n)-space first solution.
- **Uses slow and fast pointers** (one and two steps) for O(1) space.
- **Explains why they meet** if there is a cycle (the gap shrinks by one each step).
- **Guards fast and fast.next** against the list ending.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks for repeated values instead of repeated nodes; null-pointer errors on the fast pointer.
- **Good (3–4):** a visited-set solution, or Floyd's with complexity.
- **Great (5):** Floyd's with the meeting argument, and how to find the cycle's start if asked.

## Brute-force approach
Store every visited node in a set and report a revisit: O(n) time, O(n) space.

## Optimal approach
Floyd's cycle detection with slow and fast pointers. O(n) time, O(1) space.

## Edge cases a strong answer handles
Empty list; one node pointing to itself; a cycle back to the head; no cycle.

## Leveling bands
- **Entry:** a visited-set solution.
- **Mid:** Floyd's with a hint, guards correct.
- **Senior:** Floyd's unaided with the proof and the cycle-start follow-up.
