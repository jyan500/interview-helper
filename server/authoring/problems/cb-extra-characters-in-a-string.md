# Reference brief — cb-extra-characters-in-a-string: "Fewest Leftover Characters"

## What this question is really testing
Can the candidate set up a DP over positions (skip one character, or match a word here) and speed up the word matching with a set or a trie.

## Concept anchors (demonstrated capability, not keywords)
- **Defines dp[i] as the fewest leftovers in s[i:]**, with the choice of skipping s[i] or covering a word starting at i.
- **Matches words efficiently**: a set of words with substring checks, or a trie walked from i that stops at the first dead end.
- **States complexity**: O(n^2) substring checks (O(n^3) counting substring cost) with a set, O(n^2) with a trie.
- **Explains why greedy longest match fails.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy covering of the first or longest word; recursion without memoization.
- **Good (3–4):** a correct memoized or bottom-up DP with set lookups.
- **Great (5):** the DP with the trie optimization and a clear complexity comparison.

## Brute-force approach
Recursively either skip a character or take any word that starts here: exponential without memoization.

## Optimal approach
Bottom-up DP from the end, walking a trie from each position. O(n^2 + total word length).

## Edge cases a strong answer handles
No word matches (all leftover); s exactly one word (0); overlapping candidate words where the choice matters.

## Leveling bands
- **Entry:** a memoized DP with hints.
- **Mid:** the DP unaided with set lookups.
- **Senior:** all of Mid plus the trie and its trade-offs.
