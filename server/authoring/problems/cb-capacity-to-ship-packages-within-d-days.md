# Reference brief — cb-capacity-to-ship-packages-within-d-days: "Smallest Ship Capacity"

## What this question is really testing
Can the candidate binary search the answer with a greedy day-count check, choosing the right bounds.

## Concept anchors (demonstrated capability, not keywords)
- **Greedy check**: fill each day in order until the next package would overflow, count days.
- **Monotonic**: more capacity never needs more days, so binary search applies.
- **Bounds**: max(weights) (a package can't be split) to sum(weights) (one day).
- **States O(n log(sum))** time.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** starts the search at 1 (capacities below the heaviest package are impossible); reorders packages.
- **Good (3–4):** a correct binary search on the answer.
- **Great (5):** the search with the bounds and monotonicity justified.

## Brute-force approach
Try every capacity from max(weights) up: O(n x sum).

## Optimal approach
Binary search the capacity in [max, sum] with a greedy day count. O(n log(sum)).

## Edge cases a strong answer handles
days = 1 (the total); days = number of packages (the heaviest); one heavy package.

## Leveling bands
- **Entry:** binary search on the answer with a hint.
- **Mid:** the search with correct bounds.
- **Senior:** all of Mid quickly, naming the pattern.
