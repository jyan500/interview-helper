# Reference brief — cb-remove-node-from-end-of-linked-list: "Remove the Nth Node From the End"

## What this question is really testing
Can the candidate locate a node relative to the end in one pass using two pointers a fixed distance apart, and handle removing the head with a dummy node.

## Concept anchors (demonstrated capability, not keywords)
- **Uses two pointers n apart** so the trailing one stops just before the node to remove.
- **Uses a dummy head** so removing the first node needs no special case.
- **Contrasts with two passes** (count the length, then walk) and states both are O(L).
- **States O(L) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** copies values into an array and rebuilds; off by one on which node is removed; crashes when n equals the length.
- **Good (3–4):** a correct two-pass or one-pass solution with complexity.
- **Great (5):** the one-pass two-pointer solution with a dummy head, traced on removing the head.

## Brute-force approach
Count the length, then walk to the node before position L - n and unlink: two passes, O(L).

## Optimal approach
Advance a lead pointer n steps from a dummy, then move both until the lead reaches the end; unlink the trailing pointer's next. One pass, O(1) space.

## Edge cases a strong answer handles
Removing the head (n = length); removing the last node (n = 1); a one-node list.

## Leveling bands
- **Entry:** a correct two-pass solution.
- **Mid:** the one-pass two-pointer solution unaided.
- **Senior:** all of Mid quickly, with the dummy-node reasoning.
