# Reference brief — cb-find-duplicate-integer: "Find the Repeated Number"

## What this question is really testing
Can the candidate meet the constraints (no changes, O(1) memory) with Floyd's cycle detection on the index-to-value map, or binary search on counts.

## Concept anchors (demonstrated capability, not keywords)
- **Rules out the easy answers** (sorting changes the list; a set uses O(n) memory).
- **Binary searches the value range**, counting values <= middle (O(n log n), O(1) space).
- **Or models i -> nums[i] as a linked list** and uses Floyd's algorithm to find the cycle entrance, which is the duplicate (O(n)).
- **Explains why a cycle exists** and why its entrance is the repeated value.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** sorts or uses a set despite the constraints, without acknowledging them.
- **Good (3–4):** the counting binary search, correct, with complexity.
- **Great (5):** Floyd's solution with a clear explanation of the cycle and its entrance.

## Brute-force approach
Count each value by scanning: O(n^2), O(1) space.

## Optimal approach
Floyd's cycle detection on i -> nums[i]. O(n) time, O(1) space.

## Edge cases a strong answer handles
The value repeated many times; n = 1; the repeat at the ends.

## Leveling bands
- **Entry:** a set or sort solution, then the binary search with help.
- **Mid:** the counting binary search, or Floyd's with hints.
- **Senior:** Floyd's unaided with the proof.
