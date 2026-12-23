# Reference brief — cb-minimum-stack: "Stack That Knows Its Minimum"

## What this question is really testing
Can the candidate keep the minimum available in O(1) through pops, by storing the minimum alongside each element or in a second stack.

## Concept anchors (demonstrated capability, not keywords)
- **Stores each element with the minimum at that depth**, or keeps a separate stack of minimums.
- **Handles duplicates of the minimum** (a min stack must push on <=, or store pairs).
- **Explains why a single variable fails** after popping the minimum.
- **O(1) per operation.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** keeps one min variable that becomes wrong after a pop; scans for the minimum.
- **Good (3–4):** a correct pair-stack or two-stack design.
- **Great (5):** a design with the duplicate case handled and the single-variable pitfall explained.

## Brute-force approach
Scan the stack for the minimum on each getMin: O(n).

## Optimal approach
Store (value, minimum so far) on each push. O(1) per operation.

## Edge cases a strong answer handles
Popping the minimum; duplicates of the minimum; negative values.

## Leveling bands
- **Entry:** a working design with help.
- **Mid:** the pair stack unaided.
- **Senior:** all of Mid plus the O(1)-extra-space encoding trick.
