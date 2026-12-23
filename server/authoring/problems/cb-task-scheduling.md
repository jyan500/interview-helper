# Reference brief — cb-task-scheduling: "Tasks With a Cooldown"

## What this question is really testing
Can the candidate reason about the most frequent job as the bottleneck, either with a counting formula or a greedy heap simulation, and justify it.

## Concept anchors (demonstrated capability, not keywords)
- **Identifies the most frequent letter as the constraint**: its runs are separated by gaps of n.
- **Derives the formula** (max_count - 1) x (n + 1) + number of letters tied at max_count, and why the answer is at least len(tasks).
- **Or simulates greedily with a max-heap and a cooldown queue**, explaining why picking the most remaining job is right.
- **States complexity**: O(len(tasks)) for the formula; O(time x log 26) for the simulation.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** round-robins in input order; ignores that idle time can be filled by other jobs.
- **Good (3–4):** a correct heap simulation or the formula with a partial justification.
- **Great (5):** the formula derived from the 'frames' picture, the len(tasks) lower bound, and the simulation as a check.

## Brute-force approach
Simulate unit by unit, running the available letter with the most jobs left.

## Optimal approach
Counting formula: max(len(tasks), (maxCount - 1) x (n + 1) + tiedCount). O(len(tasks)) time.

## Edge cases a strong answer handles
n = 0 (just the job count); one letter only; many letters so no idling is needed; several letters tied for the most.

## Leveling bands
- **Entry:** a working simulation with guidance.
- **Mid:** the heap simulation or formula unaided, with reasoning.
- **Senior:** the formula with a crisp proof, and the variant that must keep the input order.
