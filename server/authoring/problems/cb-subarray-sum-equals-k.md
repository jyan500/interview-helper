# Reference brief — cb-subarray-sum-equals-k: "Count Subarrays With a Given Sum"

## What this question is really testing
Can the candidate use prefix sums with a hash map of counts, and explain why a sliding window fails once negative numbers are allowed.

## Concept anchors (demonstrated capability, not keywords)
- **Rewrites a subarray sum as a difference of prefix sums**: sum(i..j) = P[j+1] - P[i].
- **Counts earlier prefix sums equal to running - k** in a map, seeded with {0: 1}.
- **Explains why two pointers / a sliding window don't work** with negatives.
- **States O(n) time and O(n) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** a sliding window (wrong with negatives); forgets the {0: 1} seed; counts only once per prefix value.
- **Good (3–4):** the prefix-sum hash map, correct, with complexity.
- **Great (5):** the hash map with the seed explained, the sliding-window counterexample, and edge cases.

## Brute-force approach
Sum every subarray: O(n^2) with running sums.

## Optimal approach
One pass keeping a map of prefix-sum counts; add the count of running - k at each step. O(n) time, O(n) space.

## Edge cases a strong answer handles
k = 0 with zeros in nums; negative numbers; the whole array summing to k.

## Leveling bands
- **Entry:** reaches the prefix-sum map with a hint after the O(n^2) version.
- **Mid:** the prefix-sum map unaided with the seed.
- **Senior:** all of Mid, plus why the window fails and related variants (longest subarray with sum k).
