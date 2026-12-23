# Reference brief — cb-reverse-linked-list-ii: "Reverse Part of a Linked List"

## What this question is really testing
Can the candidate reverse a sublist in one pass and reconnect both ends, including when the reversal starts at the head.

## Concept anchors (demonstrated capability, not keywords)
- **Uses a dummy head** so left = 1 needs no special case.
- **Walks to the node before the range**, then reverses by moving nodes to the front of the range (or reverses and reconnects).
- **Reconnects both ends** correctly.
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** copies values into an array; loses the tail after the range; mishandles left = 1.
- **Good (3–4):** a correct reversal and reconnection.
- **Great (5):** the one-pass head-insertion reversal with a dummy, traced on a small example.

## Brute-force approach
Copy the values out, reverse the slice, write them back: O(n) extra space.

## Optimal approach
One pass with a dummy node, moving each node in the range to the front of the range. O(n) time, O(1) space.

## Edge cases a strong answer handles
left = right; left = 1; right = the last node; a one-node list.

## Leveling bands
- **Entry:** a correct but slower solution, or the reversal with help.
- **Mid:** the in-place reversal with the dummy node.
- **Senior:** all of Mid quickly, plus reversing in groups of k.
