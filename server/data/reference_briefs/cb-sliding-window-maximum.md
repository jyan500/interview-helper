# Reference brief — cb-sliding-window-maximum: "Maximum of Every Window"

## What this question is really testing
Can the candidate use a monotonic deque of indices so each window's maximum is at the front, giving O(n) overall.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a deque of indices with decreasing values**, dropping smaller values from the back when a new value arrives (they can never be a maximum again).
- **Drops the front index when it leaves the window.**
- **Explains the amortized O(n)** (each index enters and leaves once).
- **Can compare with a heap** (O(n log n), lazy deletion).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** recomputes each window's maximum (O(n x k)) and stops; a deque of values that can't tell when the front leaves the window.
- **Good (3–4):** a heap with lazy deletion or the deque, complexity stated.
- **Great (5):** the monotonic deque with the amortized argument and both eviction rules explained.

## Brute-force approach
Take the max of each window directly: O(n x k).

## Optimal approach
Monotonic decreasing deque of indices. O(n) time, O(k) space.

## Edge cases a strong answer handles
k = 1 (the list itself); k = n (one value); equal values; strictly increasing or decreasing input.

## Leveling bands
- **Entry:** (rarely asked) the heap approach with help.
- **Mid:** a heap or deque solution after hints.
- **Senior:** the deque unaided with the amortized argument.
