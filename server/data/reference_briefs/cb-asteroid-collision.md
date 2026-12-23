# Reference brief — cb-asteroid-collision: "Colliding Asteroids"

## What this question is really testing
Can the candidate model collisions with a stack: only a left-mover meeting earlier right-movers can collide.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps survivors on a stack**; a left-mover fights right-movers on top until it loses, ties, or none remain.
- **Handles the three outcomes** (smaller explodes, equal both explode, larger survives).
- **Explains which pairs can meet** (right-mover before left-mover only).
- **States O(n) time** (each asteroid pushed and popped once).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** collides neighbors regardless of direction; misses chain reactions.
- **Good (3–4):** a correct stack simulation with complexity.
- **Great (5):** the stack solution with the direction reasoning and amortized O(n).

## Brute-force approach
Repeatedly resolve the first colliding neighbor pair: O(n^2).

## Optimal approach
Stack of survivors. O(n) time, O(n) space.

## Edge cases a strong answer handles
Equal sizes; a large left-mover clearing many; nothing colliding.

## Leveling bands
- **Entry:** a correct simulation.
- **Mid:** the stack solution unaided.
- **Senior:** all of Mid quickly.
