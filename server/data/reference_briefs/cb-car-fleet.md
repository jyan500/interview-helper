# Reference brief — cb-car-fleet: "Cars Arriving in Fleets"

## What this question is really testing
Can the candidate reduce a motion problem to arrival times, sort by position, and see that a car joins a fleet exactly when it would arrive no later than the slowest car ahead of it.

## Concept anchors (demonstrated capability, not keywords)
- **Computes each car's unobstructed arrival time** (target - position) / speed.
- **Processes cars from closest to the target backwards**, starting a new fleet when a car's arrival time exceeds the slowest time ahead.
- **Explains the catch-up rule**, including catching up exactly at the target.
- **States O(n log n) time** for the sort; may use a stack of times.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** simulates time step by step; sorts by speed; compares only neighboring cars' speeds.
- **Good (3–4):** the sort-and-compare-arrival-times solution, correct, with complexity.
- **Great (5):** the solution with a clear argument for why only the slowest time ahead matters, and the tie at the target handled.

## Brute-force approach
Simulate the cars in small time steps until all arrive.

## Optimal approach
Sort by position descending; count cars whose arrival time is greater than every arrival time ahead. O(n log n).

## Edge cases a strong answer handles
One car; equal arrival times (one fleet); a fast car far behind that never catches up.

## Leveling bands
- **Entry:** the arrival-time idea with hints.
- **Mid:** the sorted scan unaided.
- **Senior:** all of Mid, with the argument and awareness of floating-point (compare with cross-multiplication).
