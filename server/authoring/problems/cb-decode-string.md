# Reference brief — cb-decode-string: "Decode Repeated Groups"

## What this question is really testing
Can the candidate handle nesting with a stack (or recursion), including multi-digit counts.

## Concept anchors (demonstrated capability, not keywords)
- **Pushes the string so far and the count** on '[' and combines on ']'.
- **Parses multi-digit counts** (k can be 10 or more).
- **Or uses recursion** that returns the decoded text and the position after ']'.
- **States complexity** in terms of the output length.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** single-digit counts only; fails on nesting.
- **Good (3–4):** a correct stack or recursive solution.
- **Great (5):** a clean solution with multi-digit counts and the output-size complexity.

## Brute-force approach
Repeatedly expand the innermost group with pattern matching.

## Optimal approach
One pass with a stack of (previous text, count). O(output length).

## Edge cases a strong answer handles
Nested groups; counts above 9; letters after a group; no groups at all.

## Leveling bands
- **Entry:** a correct solution with help on nesting.
- **Mid:** the stack or recursive solution unaided.
- **Senior:** all of Mid quickly.
