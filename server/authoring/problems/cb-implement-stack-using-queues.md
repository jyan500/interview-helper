# Reference brief — cb-implement-stack-using-queues: "Stack Built From Queues"

## What this question is really testing
Can the candidate reason about the order of two data structures and choose which operation pays the cost.

## Concept anchors (demonstrated capability, not keywords)
- **Rotates the queue after each push** (one queue) so the newest value is at the front, or uses two queues.
- **States the costs**: O(n) push and O(1) pop/top for the rotation approach, or the reverse.
- **Uses only the allowed queue operations.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** uses list indexing from the back (not a queue operation).
- **Good (3–4):** a correct one- or two-queue design with costs stated.
- **Great (5):** the design with the trade-off of making push or pop the expensive call.

## Brute-force approach
Two queues, moving all but the last value across on pop: O(n) pop.

## Optimal approach
One queue rotated after each push. O(n) push, O(1) pop and top.

## Edge cases a strong answer handles
Interleaved pushes and pops; a single value; empty checks.

## Leveling bands
- **Entry:** a working design.
- **Mid:** a working design with costs.
- **Senior:** both variants and when each is preferable.
