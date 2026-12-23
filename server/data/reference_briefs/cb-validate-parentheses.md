# Reference brief — cb-validate-parentheses: "Balanced Brackets"

## What this question is really testing
Can the candidate recognize last-opened-first-closed as a stack, and cover the ways a string can fail.

## Concept anchors (demonstrated capability, not keywords)
- **Pushes openers and pops on closers**, checking the popped bracket matches the closer's type.
- **Covers all three failures:** a closer with an empty stack, a mismatched type, and openers left over at the end.
- **Explains why a counter per type is not enough** (it accepts '([)]').
- **States O(n) time and O(n) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts openers and closers per type, accepting '([)]'; forgets leftover openers.
- **Good (3–4):** a correct stack solution with complexity stated.
- **Great (5):** the stack solution, all three failure cases named, and the counter counterexample explained.

## Brute-force approach
Repeatedly delete adjacent matching pairs until nothing changes: O(n^2).

## Optimal approach
One pass with a stack of open brackets. O(n) time, O(n) space.

## Edge cases a strong answer handles
Only closers (')'); only openers ('(('); odd length; interleaved types ('([)]').

## Leveling bands
- **Entry:** a correct stack solution.
- **Mid:** the stack solution unaided with all failure cases.
- **Senior:** all of Mid quickly, and can extend it (other bracket types, reporting the error position).
