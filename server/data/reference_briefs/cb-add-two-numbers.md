# Reference brief — cb-add-two-numbers: "Add Two Numbers Stored as Lists"

## What this question is really testing
Can the candidate do grade-school addition over linked lists, with a carry and lists of different lengths.

## Concept anchors (demonstrated capability, not keywords)
- **Walks both lists together**, treating a finished list as 0s.
- **Carries correctly** and adds a final node for a leftover carry.
- **Uses a dummy head** to build the result.
- **Avoids converting to integers** (100 digits overflow fixed-width types). O(max(m, n)).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** converts to integers (overflows); drops the final carry.
- **Good (3–4):** a correct digit-by-digit addition.
- **Great (5):** the addition with a dummy head, the final carry, and the forward-order variant discussed.

## Brute-force approach
Convert to big integers, add, convert back.

## Optimal approach
Digit-by-digit addition with a carry. O(max(m, n)) time.

## Edge cases a strong answer handles
Different lengths; a final carry (99 + 1); both numbers 0.

## Leveling bands
- **Entry:** a correct addition.
- **Mid:** the addition with all edge cases.
- **Senior:** all of Mid plus the most-significant-first variant (stacks or reversal).
