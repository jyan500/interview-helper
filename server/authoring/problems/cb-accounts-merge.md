# Reference brief — cb-accounts-merge: "Merge Accounts by Shared Email"

## What this question is really testing
Can the candidate see connected components over emails and merge them with union-find or a graph traversal.

## Concept anchors (demonstrated capability, not keywords)
- **Treats emails as nodes**, linking all emails within an account.
- **Union-find or DFS** to group connected emails.
- **Keeps the owner's name** per group and sorts each group's emails.
- **Explains why same-name accounts aren't merged** without a shared email.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** merges by name; merges only directly overlapping pairs once (misses chains).
- **Good (3–4):** a correct union-find or graph solution.
- **Great (5):** union-find with path compression, chains handled, and the name rule explained.

## Brute-force approach
Repeatedly merge any two accounts that share an email: O(n^2) or worse.

## Optimal approach
Union-find over emails, then group and sort. Near O(E log E) with sorting.

## Edge cases a strong answer handles
Same name, different people; chains of overlap; duplicate emails within an account.

## Leveling bands
- **Entry:** a correct merge with help.
- **Mid:** union-find or DFS unaided.
- **Senior:** all of Mid quickly.
