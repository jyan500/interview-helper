# Reference brief — cb-trapping-rain-water: "Rainwater Between Walls"

## What this question is really testing
Can the candidate turn a per-position definition (water level = min of the tallest wall on each side) into an
efficient algorithm, moving from the O(n^2) direct reading to O(n) with precomputed maxima, and ideally to O(1) extra
space with two pointers, with a correct argument for why the two-pointer step is safe.

## Concept anchors (demonstrated capability, not keywords)
- **Reads the definition correctly:** each position's water depends on the tallest wall on its left and on its right,
  and the smaller of the two bounds it.
- **Removes the repeated scans:** precomputes prefix maxima and suffix maxima so each position is O(1), giving O(n)
  time and O(n) space.
- **Justifies two pointers:** explains that when the left side's maximum is smaller than the right wall, the left
  position's water is fully determined by the left maximum, so it can be settled and the pointer moved; this is the
  part that separates memorizing from understanding.
- **Complexity stated for each version** (O(n^2)/O(1), O(n)/O(n), O(n)/O(1)).
- **Edge cases:** fewer than three walls, flat or strictly increasing/decreasing rows (no water), tall walls only at
  the ends.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts dips between adjacent walls only; or ignores one side's maximum; or cannot get a correct
  result on the examples.
- **Good (3–4):** a correct O(n) prefix/suffix maxima solution with correct complexity, or a correct two-pointer
  solution that they cannot fully justify.
- **Great (5):** the two-pointer O(n) time, O(1) space solution with a clear argument for why moving the smaller side
  is safe, plus the edge cases; may also mention the monotonic-stack alternative that fills water layer by layer.

## Brute-force approach
For each position, scan left for the tallest wall and right for the tallest wall, and add min(left max, right max)
minus its height. O(n^2) time, O(1) extra space.

## Optimal approach
Two pointers from both ends with running left and right maxima: always advance the side with the lower wall, adding
(that side's running max - its height). O(n) time, O(1) extra space. An O(n)-space alternative precomputes prefix and
suffix maxima arrays; a monotonic stack also gives O(n).

## Edge cases a strong answer handles
One or two walls (no water); all equal heights; strictly monotonic rows; zeros at the ends; a single tall wall in the
middle; very large heights (sums fit easily in Python, but mention overflow in fixed-width languages).

## Leveling bands
- **Entry:** (rarely asked) a correct brute force with understanding of the definition.
- **Mid:** reaches the prefix/suffix maxima O(n) solution, possibly with a hint.
- **Senior:** reaches two pointers or a stack with a sound justification, states all complexities, and handles the
  edge cases without prompting.
