# Reference brief — cb-daily-temperatures: "Days Until a Warmer Day"

## What this question is really testing
Can the candidate recognize the 'next greater element' pattern and solve it with a monotonic stack of days still waiting.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a stack of indices with decreasing temperatures** still waiting for a warmer day.
- **Pops and answers every waiting day colder than today**, then pushes today.
- **Explains why it's O(n)**: each index is pushed and popped once.
- **Uses strict comparison** so equal temperatures keep waiting.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** the O(n^2) scan only; a stack holding values instead of indices so distances are lost; non-strict comparison.
- **Good (3–4):** a correct monotonic stack, complexity stated.
- **Great (5):** the stack with the amortized O(n) argument and the strictness edge case.

## Brute-force approach
For each day scan forward for a warmer one: O(n^2).

## Optimal approach
Monotonic decreasing stack of indices. O(n) time, O(n) space.

## Edge cases a strong answer handles
Strictly decreasing temperatures (all 0); equal temperatures; a single day.

## Leveling bands
- **Entry:** a monotonic stack after the brute force and a hint.
- **Mid:** the stack unaided with the amortized argument.
- **Senior:** all of Mid, and the backwards-scan alternative using answers already computed.
