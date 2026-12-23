# Reference brief — cb-verifying-an-alien-dictionary: "Sorted in an Alien Alphabet"

## What this question is really testing
Can the candidate implement a custom string comparison and check sortedness with adjacent pairs.

## Concept anchors (demonstrated capability, not keywords)
- **Maps each letter to its rank** for O(1) comparisons.
- **Compares only adjacent words**, explaining why that suffices (transitivity).
- **Handles the prefix rule** (a longer word whose prefix is the next word is out of order).
- **States O(total characters) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares all pairs; ignores the prefix case; compares with the normal alphabet.
- **Good (3–4):** a correct adjacent-pair check with the prefix case.
- **Great (5):** the check with the transitivity argument and complexity.

## Brute-force approach
Convert each word to rank lists and compare with a sorted copy: O(S log n).

## Optimal approach
Compare each adjacent pair at the first differing letter. O(S), S the total characters.

## Edge cases a strong answer handles
Identical words; a word that is a prefix of the next; a single word.

## Leveling bands
- **Entry:** a correct check with the prefix case after a hint.
- **Mid:** the check unaided.
- **Senior:** all of Mid quickly, plus the reverse problem (derive the order from sorted words).
