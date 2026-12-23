# Reference brief — cb-reverse-string: "Reverse Characters in Place"

## What this question is really testing
A warm-up on two pointers swapping toward the middle.

## Concept anchors (demonstrated capability, not keywords)
- **Swaps the ends and moves inward** until the pointers meet.
- **Handles odd and even lengths.**
- **States O(n) time and O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** builds a new reversed list despite the in-place requirement.
- **Good (3–4):** a correct two-pointer swap.
- **Great (5):** a correct swap with the stopping condition explained.

## Brute-force approach
Copy in reverse order: O(n) space.

## Optimal approach
Two pointers swapping toward the middle. O(n) time, O(1) space.

## Edge cases a strong answer handles
One character; even and odd lengths.

## Leveling bands
- **Entry:** a correct swap.
- **Mid:** a correct swap quickly.
- **Senior:** trivially correct.
