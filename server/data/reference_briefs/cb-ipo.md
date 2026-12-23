# Reference brief — cb-ipo: "Maximize Capital Over Projects"

## What this question is really testing
Can the candidate see that, since capital only grows, the best move is always the most profitable affordable project, managed with a sort and a max-heap.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts projects by required capital.**
- **Pushes newly affordable projects into a max-heap of profits**, then takes the top.
- **Explains why greedy is optimal** (profits never reduce capital).
- **Stops early** when nothing is affordable. O(n log n + k log n).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** takes the cheapest project; rescans everything each round (O(n k)).
- **Good (3–4):** the greedy with rescanning, correct.
- **Great (5):** sort plus heap with the greedy argument.

## Brute-force approach
Try every sequence of projects: exponential.

## Optimal approach
Sort by capital, max-heap of affordable profits, k rounds. O(n log n).

## Edge cases a strong answer handles
Nothing affordable; k larger than the number of projects; zero-profit projects.

## Leveling bands
- **Entry:** the greedy with heavy hints.
- **Mid:** the greedy with a heap after a hint.
- **Senior:** sort plus heap unaided with the proof.
