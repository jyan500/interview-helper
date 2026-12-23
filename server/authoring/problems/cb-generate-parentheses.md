# Reference brief — cb-generate-parentheses: "All Balanced Bracket Strings"

## What this question is really testing
Can the candidate generate only valid strings with backtracking, using the open and close counts to prune.

## Concept anchors (demonstrated capability, not keywords)
- **Adds '(' while fewer than n are open**, and ')' only while closes < opens.
- **Never generates invalid strings**, so no filtering is needed.
- **Knows the count is the Catalan number** and the complexity roughly O(4^n / sqrt n).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** generates all 2^(2n) strings and filters without improvement; produces unbalanced strings.
- **Good (3–4):** correct pruned backtracking.
- **Great (5):** pruned backtracking with the Catalan-number complexity discussion.

## Brute-force approach
Generate every string of n of each bracket and keep the balanced ones: O(2^(2n) x n).

## Optimal approach
Backtracking with open/close counts. O(Catalan(n) x n).

## Edge cases a strong answer handles
n = 1; the count for n = 3 (5) as a sanity check.

## Leveling bands
- **Entry:** a correct backtracking solution with help.
- **Mid:** pruned backtracking unaided.
- **Senior:** all of Mid with the complexity argument.
