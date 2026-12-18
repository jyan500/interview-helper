# Reference brief — cb-word-break: "Split Into Dictionary Words"

## What this question is really testing
Can the candidate spot overlapping subproblems in a recursive split and memoize on the position, giving a polynomial DP.

## Concept anchors (demonstrated capability, not keywords)
- **Defines can_end[i]: the first i characters split into words**, with can_end[0] = true.
- **Uses a set for word lookup** and explains why repeated suffixes make plain recursion exponential.
- **States O(n^2) checks** (or O(n x max word length)) and the substring cost; may use a trie.
- **Handles reuse of words** and dictionary words that are prefixes of each other.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** greedy longest-match (fails on 'cats' vs 'cat' choices); recursion with no memoization.
- **Good (3–4):** a correct memoized recursion or bottom-up DP with complexity stated.
- **Great (5):** the DP with the max-word-length bound or a trie, and a clear account of why memoization works.

## Brute-force approach
Recursively try every dictionary word as the next piece: exponential.

## Optimal approach
DP over prefix lengths: can_end[e] if some can_end[s] and s[s:e] is a word. O(n x L) checks with L the longest word.

## Edge cases a strong answer handles
A word that's a prefix of another (cat / cats); s equal to a single word; no possible split.

## Leveling bands
- **Entry:** memoized recursion or DP after a hint about repeated work.
- **Mid:** the DP unaided with complexity.
- **Senior:** all of Mid, with the trie or length-bound optimization and the 'return all splits' variant.
