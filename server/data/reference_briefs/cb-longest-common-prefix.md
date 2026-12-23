# Reference brief — cb-longest-common-prefix: "Longest Shared Prefix"

## What this question is really testing
Can the candidate compare strings character by character and stop at the right moment, handling empty strings and a single word.

## Concept anchors (demonstrated capability, not keywords)
- **Shrinks a running prefix** word by word, or scans column by column across all words.
- **Stops at the shortest word** and at the first mismatch.
- **States O(total characters) time** and O(1) extra space beyond the result.
- **Mentions alternatives** (sorting and comparing first and last, or a trie).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares only the first two words; index errors on shorter words.
- **Good (3–4):** a correct horizontal or vertical scan with complexity.
- **Great (5):** a clean scan with edge cases and one alternative compared.

## Brute-force approach
Try every prefix length of the shortest word and test all words: O(S x min length).

## Optimal approach
Vertical scan or a shrinking prefix: O(S) time, S the total number of characters.

## Edge cases a strong answer handles
A single word (itself); an empty string in the list; no common first letter.

## Leveling bands
- **Entry:** a correct scan.
- **Mid:** a correct scan with edge cases.
- **Senior:** all of Mid plus a trie or sorting variant and when each helps.
