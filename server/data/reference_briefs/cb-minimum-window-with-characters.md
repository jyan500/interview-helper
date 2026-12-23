# Reference brief — cb-minimum-window-with-characters: "Smallest Window Containing All Letters"

## What this question is really testing
Can the candidate run a variable-size sliding window: expand until the window covers t, then shrink from the left while it still does, tracking coverage in O(1).

## Concept anchors (demonstrated capability, not keywords)
- **Counts what t needs** and tracks how many required characters are still missing.
- **Expands right until covered, then shrinks left** while staying covered, recording the best window.
- **Handles repeated characters in t** (counts, not a set) and the tie rule.
- **States O(|s| + |t|) time** and O(alphabet) space.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** checks every substring; treats t as a set and ignores repeats; recomputes coverage from scratch for each window.
- **Good (3–4):** a correct sliding window with counts, complexity stated.
- **Great (5):** the window with an O(1) 'missing' counter, the tie rule handled, and edge cases traced.

## Brute-force approach
Check every substring for coverage, shortest first: O(|s|^2 x alphabet).

## Optimal approach
Sliding window with a need-count map and a missing counter. O(|s| + |t|) time.

## Edge cases a strong answer handles
t longer than s; no valid window; t with repeated characters; case differences; several equally short windows.

## Leveling bands
- **Entry:** (rarely asked) a correct but slow solution with understanding.
- **Mid:** the sliding window with guidance on shrinking.
- **Senior:** the sliding window unaided with the O(1) coverage counter.
