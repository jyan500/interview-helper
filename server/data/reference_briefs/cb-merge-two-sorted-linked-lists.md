# Reference brief — cb-merge-two-sorted-linked-lists: "Merge Two Sorted Linked Lists"

## What this question is really testing
Can the candidate merge two sorted sequences with pointers, splicing existing nodes instead of copying, and handle the leftover tail and empty inputs cleanly.

## Concept anchors (demonstrated capability, not keywords)
- **Compares the two front nodes and links the smaller one**, advancing only that list.
- **Uses a dummy head** (or careful first-node handling) to avoid special cases.
- **Attaches the remaining tail in one step** once one list runs out.
- **States O(n + m) time and O(1) extra space** (iterative), and knows the recursive version uses O(n + m) stack.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** collects all values and sorts them, ignoring that the inputs are sorted; loses nodes; mishandles an empty list.
- **Good (3–4):** a correct iterative or recursive merge with complexity stated.
- **Great (5):** a clean iterative merge with a dummy head, the tail attached at once, and both empty cases traced.

## Brute-force approach
Collect all values, sort, rebuild: O((n + m) log(n + m)).

## Optimal approach
Walk both lists with a dummy head, linking the smaller front node each step, then attach the remainder. O(n + m) time, O(1) extra space.

## Edge cases a strong answer handles
One or both lists empty; equal values in both lists; one list entirely smaller than the other.

## Leveling bands
- **Entry:** a correct merge, possibly recursive.
- **Mid:** the iterative merge with a dummy head unaided.
- **Senior:** all of Mid, plus how it extends to merging k lists (heap or pairwise merging).
