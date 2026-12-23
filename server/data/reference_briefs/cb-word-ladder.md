# Reference brief — cb-word-ladder: "Shortest Word Ladder"

## What this question is really testing
Can the candidate model words as graph nodes connected by one-letter changes and find the shortest path with BFS, generating neighbors efficiently.

## Concept anchors (demonstrated capability, not keywords)
- **Uses BFS** (unweighted shortest path) and explains why DFS is wrong here.
- **Generates neighbors by changing one letter at a time** (26 x L per word), or with wildcard patterns like h*t, instead of comparing all pairs.
- **Marks words visited when enqueued** to avoid re-processing.
- **States O(N x L x 26) time** and can mention bidirectional BFS.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** DFS for shortest path; compares every pair of words on every step; forgets to check end is in the list.
- **Good (3–4):** a correct BFS with one-letter neighbor generation and complexity.
- **Great (5):** BFS with wildcard buckets or bidirectional search, with the cost trade-offs explained.

## Brute-force approach
Build the full graph by comparing all pairs of words: O(N^2 x L), then BFS.

## Optimal approach
BFS from begin, generating neighbors by changing each letter and checking a set. O(N x L x 26 x L).

## Edge cases a strong answer handles
end not in the list (0); begin one letter from end (2); begin itself appearing in the list.

## Leveling bands
- **Entry:** (rarely asked) a BFS with help building the graph.
- **Mid:** BFS with efficient neighbor generation after a hint.
- **Senior:** BFS unaided, plus bidirectional BFS or wildcard buckets.
