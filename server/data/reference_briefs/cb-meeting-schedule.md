# Reference brief — cb-meeting-schedule: "Attend Every Meeting"

## What this question is really testing
Can the candidate see that after sorting by start time, only neighbors need comparing, and apply the stated boundary rule (touching is fine) exactly.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts by start and compares each meeting with the previous one's end**, and explains why non-neighbors can't overlap if neighbors don't.
- **Uses a strict comparison** (start < previous end) to match the rule that touching meetings don't overlap.
- **States O(n log n) time** for the sort and O(1) extra space (beyond the sort).
- **Handles zero or one meeting.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares meetings in input order without sorting; or treats touching meetings as overlapping.
- **Good (3–4):** sort and neighbor check, correct comparison, complexity stated.
- **Great (5):** all of Good plus the argument for why neighbors suffice and clean edge cases.

## Brute-force approach
Compare every pair: O(n^2).

## Optimal approach
Sort by start; return false if any meeting starts before the previous one ends. O(n log n) time.

## Edge cases a strong answer handles
No meetings (true); back-to-back meetings (true); one meeting nested inside another; identical meetings.

## Leveling bands
- **Entry:** the sorted neighbor check, possibly with help on the boundary.
- **Mid:** the sorted check unaided, boundary right.
- **Senior:** all of Mid, and can extend to counting rooms needed (a heap or a sweep).
