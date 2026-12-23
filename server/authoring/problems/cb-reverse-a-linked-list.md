# Reference brief — cb-reverse-a-linked-list: "Reverse a Singly Linked List"

## What this question is really testing
Can the candidate manipulate pointers safely: reverse links in one pass without losing the rest of the list.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps three references** (previous, current, next) and explains why the next node must be saved before the link is flipped.
- **Returns the right head** (the old tail) and leaves the old head pointing at nothing.
- **Can also do it recursively** and explain the O(n) stack cost.
- **States O(n) time and O(1) space** for the iterative version.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** copies values into an array and rebuilds a new list without explaining the in-place requirement; loses the remainder of the list; returns the old head.
- **Good (3–4):** a correct iterative reversal with complexity stated, maybe after tracing a bug.
- **Great (5):** a clean iterative reversal traced on the example, plus the recursive version and its stack cost.

## Brute-force approach
Copy the values out, then rebuild or overwrite in reverse: O(n) time, O(n) extra space.

## Optimal approach
Iterate once, pointing each node at the previous one. O(n) time, O(1) space.

## Edge cases a strong answer handles
An empty list; a single node; two nodes.

## Leveling bands
- **Entry:** a correct reversal, possibly with help on the pointer order.
- **Mid:** the iterative version unaided, with complexity and edge cases.
- **Senior:** both versions, with the space trade-off, quickly and cleanly.
