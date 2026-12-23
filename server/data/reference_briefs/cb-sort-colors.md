# Reference brief — cb-sort-colors: "Sort Three Colors in One Pass"

## What this question is really testing
Can the candidate implement the Dutch national flag partition with three pointers, getting the swap rules right.

## Concept anchors (demonstrated capability, not keywords)
- **Three pointers**: everything before low is 0, after high is 2, and middle scans.
- **Swapping a 2 doesn't advance middle** (the swapped-in value is unchecked).
- **Contrasts with counting sort** (two passes).
- **States O(n) time, O(1) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a library sort; counting in two passes presented as one pass; advancing middle after a swap with high.
- **Good (3–4):** counting sort in two passes, or a correct three-pointer pass.
- **Great (5):** the three-pointer pass with the invariant and the no-advance rule explained.

## Brute-force approach
Count each color, then rewrite: two passes, O(n).

## Optimal approach
Dutch national flag partition. One pass, O(1) space.

## Edge cases a strong answer handles
All one color; already sorted; reverse sorted.

## Leveling bands
- **Entry:** counting sort.
- **Mid:** the three-pointer pass with a hint.
- **Senior:** the pass unaided with the invariant.
