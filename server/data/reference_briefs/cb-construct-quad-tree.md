# Reference brief — cb-construct-quad-tree: "Build a Quad Tree"

## What this question is really testing
Can the candidate recurse on quarters, stopping at uniform regions, and check uniformity efficiently.

## Concept anchors (demonstrated capability, not keywords)
- **Recurses on the four quarters** in the stated order.
- **Stops at a uniform region**, checked by scanning or with a 2-D prefix sum.
- **Or builds bottom-up**, merging four equal leaves into one.
- **States O(n^2 log n)** with scanning, O(n^2) with prefix sums or bottom-up merging.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** splits uniform regions anyway; wrong quarter order.
- **Good (3–4):** a correct recursive build with scanning.
- **Great (5):** the build with prefix sums or bottom-up merging, and the complexity explained.

## Brute-force approach
Recursively scan each region for uniformity: O(n^2 log n).

## Optimal approach
Recursion with a 2-D prefix sum for O(1) uniformity checks. O(n^2).

## Edge cases a strong answer handles
A uniform grid (a single leaf); 1 by 1; a checkerboard (fully split).

## Leveling bands
- **Entry:** a correct recursive build.
- **Mid:** the recursive build unaided.
- **Senior:** all of Mid with an O(n^2) uniformity check.
