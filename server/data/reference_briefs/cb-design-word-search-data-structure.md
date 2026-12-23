# Reference brief — cb-design-word-search-data-structure: "Word Dictionary With Wildcards"

## What this question is really testing
Can the candidate extend a trie search to branch on '.' with DFS, and reason about the cost.

## Concept anchors (demonstrated capability, not keywords)
- **Trie for added words** with end markers.
- **DFS on search**: follow the exact child for letters, try every child for '.'.
- **Requires the end marker** at the final position (length must match).
- **Discusses complexity**: O(L) without dots, up to O(26^d x L) with d dots.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** regex over every word; ignores word length; '.' matching zero letters.
- **Good (3–4):** a correct trie with DFS for dots.
- **Great (5):** the trie DFS with the cost of dots and an iterative version.

## Brute-force approach
Compare the pattern with every stored word: O(words x L).

## Optimal approach
Trie plus DFS on wildcards. O(L) without dots.

## Edge cases a strong answer handles
All dots; a pattern longer than any word; a word that's a prefix of another.

## Leveling bands
- **Entry:** a working dictionary, maybe by scanning.
- **Mid:** the trie DFS unaided.
- **Senior:** all of Mid with the complexity discussion.
