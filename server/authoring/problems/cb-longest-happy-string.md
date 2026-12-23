# Reference brief — cb-longest-happy-string: "Longest String Without Triple Letters"

## What this question is really testing
Can the candidate run a greedy with a max-heap that places the most plentiful letter unless it would make a triple, in which case it places the next one.

## Concept anchors (demonstrated capability, not keywords)
- **Max-heap by remaining count.**
- **Places the top letter** unless the last two letters are already that letter; then places the second letter instead, or stops if there is none.
- **Explains why the greedy gives the longest string.**
- **States O(a + b + c) time** (the heap has at most 3 entries).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** places letters round-robin; stops too early; produces triples.
- **Good (3–4):** a correct heap greedy.
- **Great (5):** the greedy with an argument for why it is longest and edge cases traced.

## Brute-force approach
Search over (counts left, last letter, run length) for the longest string.

## Optimal approach
Max-heap greedy that skips a letter about to triple. O(a + b + c).

## Edge cases a strong answer handles
Only one letter available (at most two); balanced counts (use everything); two letters zero.

## Leveling bands
- **Entry:** a correct greedy with help.
- **Mid:** the heap greedy unaided.
- **Senior:** all of Mid with the justification.
