# Reference brief — cb-merge-k-sorted-linked-lists: "Merge k Sorted Linked Lists"

## What this question is really testing
Can the candidate generalize the two-list merge to k lists efficiently, with a min-heap of the current heads or pairwise divide-and-conquer merging.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a min-heap of the k current heads**, popping the smallest and pushing its successor.
- **Or merges lists in pairs** (like merge sort) and explains why that's O(N log k) while merging one by one is O(N x k).
- **Breaks heap ties** safely (an index in the tuple) in languages that can't compare nodes.
- **Handles empty lists and k = 0.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** concatenates and sorts without discussion; merges sequentially and calls it optimal; crashes on empty lists.
- **Good (3–4):** a heap or pairwise merge with O(N log k) stated.
- **Great (5):** both approaches compared, with tie-breaking and the space trade-off explained.

## Brute-force approach
Collect all values and sort: O(N log N). Or merge lists one at a time: O(N x k).

## Optimal approach
Min-heap of current heads: O(N log k) time, O(k) space. Pairwise merging is also O(N log k).

## Edge cases a strong answer handles
k = 0; all lists empty; one list; duplicate values across lists.

## Leveling bands
- **Entry:** (rarely asked) a sequential merge with understanding of its cost.
- **Mid:** the heap solution with a hint.
- **Senior:** heap or divide-and-conquer unaided, with both compared.
