# Reference brief — cb-reverse-nodes-in-k-group: "Reverse a List in Groups of k"

## What this question is really testing
Can the candidate reverse fixed-size groups in place and reconnect them, leaving a short tail alone.

## Concept anchors (demonstrated capability, not keywords)
- **Checks that k nodes remain** before reversing a group.
- **Reverses each group** and reconnects the previous group's tail to the new group head.
- **Uses a dummy head** to simplify the first group.
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** reverses the leftover tail; loses links between groups; copies values into an array.
- **Good (3–4):** a correct group reversal, maybe recursive (O(n / k) stack).
- **Great (5):** the iterative in-place version with the reconnection traced.

## Brute-force approach
Copy values out, reverse slices, write back: O(n) extra space.

## Optimal approach
Iterative group reversal with a dummy head. O(n) time, O(1) space.

## Edge cases a strong answer handles
k = 1 (unchanged); k equal to the length; a leftover tail.

## Leveling bands
- **Entry:** a correct solution with help on reconnection.
- **Mid:** the in-place reversal with hints.
- **Senior:** the in-place reversal unaided.
