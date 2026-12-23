# Reference brief — cb-hand-of-straights: "Split Cards Into Straights"

## What this question is really testing
Can the candidate see that the smallest remaining card must start a group, and implement that greedy with counts.

## Concept anchors (demonstrated capability, not keywords)
- **Checks divisibility** by groupSize first.
- **Greedy**: the smallest remaining card must start a straight; consume one of each following value.
- **Uses a count map over sorted values** (or a heap) to do it efficiently.
- **States O(n log n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** groups arbitrary cards; doesn't use the smallest card as a start; O(n^2) list removals.
- **Good (3–4):** a correct greedy with counts.
- **Great (5):** the greedy with the argument for why the smallest card must start a group.

## Brute-force approach
Repeatedly remove a straight starting at the smallest card from a sorted list: O(n^2).

## Optimal approach
Sorted distinct values with counts, consuming whole runs at once. O(n log n).

## Edge cases a strong answer handles
Size 1 (always true); a hand not divisible by the size; duplicate runs.

## Leveling bands
- **Entry:** a correct greedy with help.
- **Mid:** the greedy unaided.
- **Senior:** all of Mid with the proof.
