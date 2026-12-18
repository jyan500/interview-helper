# Reference brief — cb-largest-rectangle-in-histogram: "Largest Rectangle Under the Bars"

## What this question is really testing
Can the candidate find, for each bar, how far a rectangle of its height extends left and right, using a monotonic stack to get all of those boundaries in one pass.

## Concept anchors (demonstrated capability, not keywords)
- **Frames each candidate rectangle by its shortest bar**, extending to the nearest shorter bar on each side.
- **Uses an increasing stack of (start index, height)**, computing areas as bars are popped.
- **Flushes the stack at the end** (a sentinel 0 or a final loop).
- **States O(n) time and O(n) space**, and the amortized argument.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** only checks single bars or adjacent pairs; uses the tallest bar; O(n^3) with no improvement.
- **Good (3–4):** the O(n^2) expand-from-each-bar approach well explained, or a monotonic stack with minor bugs.
- **Great (5):** the monotonic stack solution, the sentinel, and a correct trace of an example.

## Brute-force approach
For each starting bar, extend right tracking the minimum height: O(n^2).

## Optimal approach
One pass with an increasing stack; pop and compute an area whenever a shorter bar arrives. O(n) time, O(n) space.

## Edge cases a strong answer handles
All bars equal; strictly increasing or decreasing heights; zero-height bars; a single bar.

## Leveling bands
- **Entry:** (rarely asked) the O(n^2) approach with understanding.
- **Mid:** the O(n^2) approach, reaching the stack with substantial hints.
- **Senior:** the monotonic stack unaided with the amortized argument.
