# Reference brief — cb-max-water-container: "Most Water Between Two Lines"

## What this question is really testing
Can the candidate justify a two-pointer greedy: starting from the widest pair, moving the shorter line is the only move that can possibly improve the area.

## Concept anchors (demonstrated capability, not keywords)
- **Starts with the widest container** (both ends).
- **Moves the pointer at the shorter line**, and explains why moving the taller one can never help (the width shrinks and the height is still capped by the shorter line).
- **States O(n) time and O(1) space.**
- **Distinguishes this from trapping rain water** (only two lines matter; lines between are ignored).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks only adjacent lines or the two tallest; moves the taller pointer; confuses it with trapped rainwater.
- **Good (3–4):** the two-pointer solution with a partial justification and complexity.
- **Great (5):** the two-pointer solution with a crisp proof of why discarding the shorter line is safe.

## Brute-force approach
Check every pair: O(n^2).

## Optimal approach
Two pointers from the ends, always moving the shorter line inward. O(n) time, O(1) space.

## Edge cases a strong answer handles
Two lines; equal heights at both ends; zero-height lines; heights increasing toward the middle.

## Leveling bands
- **Entry:** two pointers after the brute force, with a hint.
- **Mid:** two pointers unaided with a justification.
- **Senior:** all of Mid with a rigorous argument.
