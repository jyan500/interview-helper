# Reference brief — cb-implement-prefix-tree: "Implement a Trie"

## What this question is really testing
Can the candidate implement a trie with child links per letter and an end-of-word marker.

## Concept anchors (demonstrated capability, not keywords)
- **Nodes with children per letter** (array of 26 or a map) and an end-of-word flag.
- **search requires the end flag**; startsWith only requires the path to exist.
- **States O(L) per operation** and the memory trade-off of arrays versus maps.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** stores words in a list and scans; search returns true for prefixes.
- **Good (3–4):** a correct trie.
- **Great (5):** a trie with the array/map trade-off and a shared walk helper.

## Brute-force approach
A set of words, scanning for prefixes: O(total length) per startsWith.

## Optimal approach
Trie with an end marker. O(L) per operation.

## Edge cases a strong answer handles
A word that's a prefix of another; searching a prefix that isn't a word; empty trie.

## Leveling bands
- **Entry:** a working trie.
- **Mid:** a clean trie unaided.
- **Senior:** all of Mid plus delete or counting variants.
