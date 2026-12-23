# Reference brief — cb-non-cyclical-number: "Digit-Square Chain"

## What this question is really testing
Can the candidate recognize cycle detection in a sequence of numbers and bound why it must either reach 1 or repeat.

## Concept anchors (demonstrated capability, not keywords)
- **Detects a repeat** with a seen set, or with Floyd's slow and fast pointers for O(1) space.
- **Explains why the sequence can't grow forever** (a large number's digit-square sum is much smaller), so it must hit 1 or cycle.
- **Extracts digits correctly.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** loops without a stopping rule; a fixed iteration cap with no reasoning.
- **Good (3–4):** a correct seen-set solution.
- **Great (5):** Floyd's version with the boundedness argument.

## Brute-force approach
Follow the sequence, remembering every value seen: stops on 1 or a repeat.

## Optimal approach
Floyd's cycle detection on the sequence. O(log n) per step, O(1) space.

## Edge cases a strong answer handles
n = 1; numbers that reach 1 quickly (10, 100); unhappy numbers entering the 4 cycle.

## Leveling bands
- **Entry:** a correct seen-set solution.
- **Mid:** seen set with the boundedness argument.
- **Senior:** Floyd's version and the argument.
