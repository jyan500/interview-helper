# Reference brief — cb-two-integer-sum: "Pair With Target Sum"

## What this question is really testing
Can the candidate trade space for time: replace the check of every pair with a lookup of each value's needed partner in a hash map, in a single pass.

## Concept anchors (demonstrated capability, not keywords)
- **Starts from the O(n^2) pair check and explains its cost.**
- **Uses a hash map from value to index** and looks up target - value before inserting, which is what stops a value pairing with itself.
- **States O(n) time and O(n) space**, and the trade-off against sorting (which loses the indices unless they are carried along).
- **Handles duplicates and negatives** (for example [3, 3] with target 6).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only the nested loops, or a hash-map version that can use the same position twice.
- **Good (3–4):** a correct one-pass or two-pass hash map with complexity stated.
- **Great (5):** the one-pass map, explains why the lookup comes before the insert, and compares it with sort-plus-two-pointers.

## Brute-force approach
Check every pair of positions: O(n^2) time, O(1) space.

## Optimal approach
One pass with a map from value to index: for each value, return the stored index of target - value if present, else store the value. O(n) time, O(n) space.

## Edge cases a strong answer handles
Duplicate values that form the pair; negative numbers and zero; the pair at the very end.

## Leveling bands
- **Entry:** reaches the hash map with a nudge and handles the duplicate case.
- **Mid:** the one-pass hash map unaided, with complexity and edge cases.
- **Senior:** all of Mid quickly; discusses the sorted-input variant and memory trade-offs.
