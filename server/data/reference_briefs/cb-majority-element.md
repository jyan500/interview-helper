# Reference brief — cb-majority-element: "Majority Value"

## What this question is really testing
Can the candidate go beyond counting with a hash map to the Boyer-Moore voting idea, and explain why it works.

## Concept anchors (demonstrated capability, not keywords)
- **Counts with a hash map** as a correct first solution (O(n) time, O(n) space).
- **Or sorts and takes the middle element**, explaining why the majority must be there.
- **Explains Boyer-Moore voting**: pairing off different values never removes the majority entirely.
- **States O(n) time and O(1) space** for voting.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** returns the most frequent value without using the guarantee; O(n^2) counting.
- **Good (3–4):** a hash-map or sort solution with complexity.
- **Great (5):** Boyer-Moore voting with a clear correctness argument.

## Brute-force approach
Count each value by scanning the list: O(n^2).

## Optimal approach
Boyer-Moore voting: keep a candidate and a counter. O(n) time, O(1) space.

## Edge cases a strong answer handles
A single element; the majority at the end; negative values.

## Leveling bands
- **Entry:** a hash-map count.
- **Mid:** a hash map or sort, and discussion of the O(1)-space idea with a hint.
- **Senior:** Boyer-Moore unaided with the argument, plus the 'more than n/3' variant.
