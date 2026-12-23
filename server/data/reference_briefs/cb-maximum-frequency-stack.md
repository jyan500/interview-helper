# Reference brief — cb-maximum-frequency-stack: "Most Frequent Element Stack"

## What this question is really testing
Can the candidate group pushes by frequency level (a stack per frequency) so the most frequent, most recent value is always on top of the highest group.

## Concept anchors (demonstrated capability, not keywords)
- **Tracks each value's frequency** in a map.
- **Keeps a stack per frequency**: pushing a value onto group f when its frequency becomes f.
- **Pops from the highest non-empty group**, which handles the tie rule automatically.
- **O(1) per operation.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a heap without a recency tie-break; scanning the stack on each pop.
- **Good (3–4):** a correct heap with (frequency, push time) keys, O(log n).
- **Great (5):** the stack-per-frequency design in O(1), with the tie rule explained.

## Brute-force approach
Scan the stack for the most frequent value on each pop: O(n).

## Optimal approach
Frequency map plus a stack per frequency. O(1) per operation.

## Edge cases a strong answer handles
All distinct values (behaves like a stack); one repeated value; ties.

## Leveling bands
- **Entry:** a working design with help.
- **Mid:** the heap design, or groups with a hint.
- **Senior:** the stack-per-frequency design unaided.
