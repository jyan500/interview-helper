# Reference brief — cb-search-for-word-ii: "Find Every Word in a Letter Grid"

## What this question is really testing
Can the candidate search for many words at once by walking a trie alongside the grid DFS, instead of running a separate search per word.

## Concept anchors (demonstrated capability, not keywords)
- **Builds a trie of the words** and runs one DFS per cell that follows the trie.
- **Stops a branch as soon as the trie has no matching child.**
- **Avoids duplicates** by removing a word from the trie (or marking it) once found, and prunes emptied trie nodes.
- **Discusses complexity** against the per-word approach (O(words x cells x 3^L)).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** runs the single-word search for every word with no shared work; reports duplicates; reuses cells.
- **Good (3–4):** a trie-guided DFS that is correct, with a rough complexity comparison.
- **Great (5):** the trie DFS with found-word removal and node pruning, and a clear comparison with the per-word approach.

## Brute-force approach
Run a backtracking search for each word separately: O(words x cells x 3^L).

## Optimal approach
Trie of words plus one backtracking DFS from each cell following the trie. O(cells x 3^L) roughly, independent of the number of words.

## Edge cases a strong answer handles
Words sharing prefixes (DOG, DOGS); a word appearing along two paths (report once); words longer than the number of cells.

## Leveling bands
- **Entry:** (rarely asked) a per-word search with understanding of its cost.
- **Mid:** the trie approach after a hint.
- **Senior:** the trie DFS unaided with pruning and de-duplication.
