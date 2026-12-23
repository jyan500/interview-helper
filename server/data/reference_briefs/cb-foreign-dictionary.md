# Reference brief — cb-foreign-dictionary: "Alien Alphabet Order"

## What this question is really testing
Can the candidate derive ordering rules from adjacent words and topologically sort the letters, detecting contradictions.

## Concept anchors (demonstrated capability, not keywords)
- **Compares adjacent words** at the first differing letter to get one rule each.
- **Detects the prefix contradiction** (a longer word before its own prefix).
- **Topological sort** (Kahn's or DFS), returning empty on a cycle.
- **Includes letters with no rules.** O(total characters).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares non-adjacent pairs or every differing letter; misses the prefix case; drops isolated letters.
- **Good (3–4):** a correct graph build and topological sort.
- **Great (5):** the solution with both contradiction cases explained.

## Brute-force approach
Try every letter permutation and check the list: factorial.

## Optimal approach
Rules from adjacent words, then topological sort. O(total characters).

## Edge cases a strong answer handles
A single word (any order of its letters); prefix contradiction; a cycle.

## Leveling bands
- **Entry:** (rarely asked) a graph build with help.
- **Mid:** the topological sort with hints.
- **Senior:** the full solution unaided.
