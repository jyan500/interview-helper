# Reference brief — cb-implement-queue-using-stacks: "Queue Built From Stacks"

## What this question is really testing
Can the candidate use two stacks so values are reversed once, and explain amortized O(1).

## Concept anchors (demonstrated capability, not keywords)
- **Keeps an incoming and an outgoing stack**, moving values across only when outgoing is empty.
- **Explains amortized O(1)**: each value is moved at most once.
- **Uses only the allowed stack operations.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** moves everything back and forth on every call (O(n) each); uses list indexing from the front.
- **Good (3–4):** the two-stack design, with costs stated.
- **Great (5):** the two-stack design with a clear amortized argument.

## Brute-force approach
Move all values to a second stack and back on every pop: O(n) per pop.

## Optimal approach
Two stacks, refilling outgoing only when empty. Amortized O(1) per call.

## Edge cases a strong answer handles
Interleaved pushes and pops; peek after a push into an empty outgoing stack.

## Leveling bands
- **Entry:** a working design.
- **Mid:** the lazy two-stack design.
- **Senior:** all of Mid with the amortized proof.
