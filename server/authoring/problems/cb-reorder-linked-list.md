# Reference brief — cb-reorder-linked-list: "Reorder a Linked List"

## What this question is really testing
Can the candidate combine three linked-list techniques in place: find the middle with slow and fast pointers, reverse the second half, and merge alternately.

## Concept anchors (demonstrated capability, not keywords)
- **Finds the middle** with slow and fast pointers.
- **Reverses the second half** in place.
- **Weaves the two halves**, ending the list correctly (no cycle left behind).
- **States O(n) time, O(1) space**, versus O(n) space with an array or stack.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** copies values into an array and rewrites them, ignoring 'change the links'; leaves a cycle.
- **Good (3–4):** a correct array- or stack-based solution, or the in-place one with bugs fixed.
- **Great (5):** the three-step in-place solution, traced on odd and even lengths.

## Brute-force approach
Store the nodes in an array and relink from both ends: O(n) space.

## Optimal approach
Middle, reverse, merge. O(n) time, O(1) space.

## Edge cases a strong answer handles
One or two nodes; odd and even lengths.

## Leveling bands
- **Entry:** an array-based solution.
- **Mid:** the in-place three steps with hints.
- **Senior:** the in-place solution unaided.
