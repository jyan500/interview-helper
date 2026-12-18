# Reference brief — cb-roman-to-integer: "Roman Numeral Value"

## What this question is really testing
Can the candidate turn a set of written rules into a simple scan, spotting that the subtractive rule is just 'a symbol smaller than the next one counts as negative'.

## Concept anchors (demonstrated capability, not keywords)
- **Maps symbols to values** with a lookup table.
- **Handles subtraction with a one-symbol lookahead** (or a right-to-left scan), instead of hard-coding every pair as a special case.
- **Traces MCMXCIV correctly.**
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** adds every symbol's value, ignoring subtraction; or special-cases pairs in a way that double-counts.
- **Good (3–4):** a correct scan with lookahead or explicit pair handling, complexity stated.
- **Great (5):** the lookahead (or right-to-left) rule explained in one sentence, traced on both examples.

## Brute-force approach
Match the six two-letter pairs first, then single symbols, scanning left to right: O(n).

## Optimal approach
One pass: subtract a symbol's value when the next symbol is larger, else add it. O(n) time, O(1) space.

## Edge cases a strong answer handles
A single symbol; a numeral made only of subtractive pairs; the largest value (MMMCMXCIX).

## Leveling bands
- **Entry:** a correct solution, pair-matching is fine.
- **Mid:** the lookahead rule unaided.
- **Senior:** all of Mid quickly; may discuss validating input or the reverse conversion.
