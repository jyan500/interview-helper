# Reference brief — cb-merge-intervals: "Merge Overlapping Ranges"

## What this question is really testing
Can the candidate see that ordering the intervals turns a pairwise problem into a single linear sweep, and handle the
boundary rule exactly as stated (touching intervals overlap). Tests sorting as a tool, careful comparison logic, and
clean handling of nested and chained overlaps.

## Concept anchors (demonstrated capability, not keywords)
- **Explains why sorting by start works:** once sorted, an interval can only overlap the group currently being built,
  so one pass with a "current merged interval" is enough.
- **The right overlap test**, including touching endpoints (`start <= current end`), as the statement defines.
- **Extends with the larger end**, so an interval nested inside another ([1, 10] then [2, 3]) does not shrink it.
- **Complexity:** O(n log n) time for the sort, O(n) output space, and can say what the sort costs versus the sweep.
- **Edge cases:** a single interval, all intervals merging into one, zero-length intervals like [5, 5], unsorted
  input, duplicates.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** compares only neighbors in the original (unsorted) order; or uses `<` and so leaves touching
  intervals apart; or replaces the end instead of taking the maximum, breaking nested intervals.
- **Good (3–4):** sorts and sweeps correctly with the inclusive test, states O(n log n), handles the main edge cases.
  Minor slips caught when tracing an example.
- **Great (5):** all of Good, explains the sweep's invariant, traces both examples, discusses nested and chained
  overlaps unprompted, and can say how the approach changes if intervals arrive in a stream or are already sorted.

## Brute-force approach
Repeatedly find any two overlapping intervals and replace them with their union until no pair overlaps, then sort.
O(n^3) in the worst case (O(n^2) pair checks per merge, up to n merges).

## Optimal approach
Sort by start. Keep a list of merged intervals; for each interval, if its start is at most the last merged end,
extend that end to the maximum of the two ends, otherwise start a new merged interval. O(n log n) time, O(n) space for
the output (plus the sort's space).

## Edge cases a strong answer handles
Touching intervals ([1, 4] and [4, 7] merge); an interval contained in another; many intervals collapsing into one;
a single interval; zero-length intervals; input in reverse or random order.

## Leveling bands
- **Entry:** reaches the sort-and-sweep with some help and gets the inclusive boundary right when reminded.
- **Mid:** the sort-and-sweep unaided, correct boundary and nested handling, correct complexity.
- **Senior:** all of Mid quickly and cleanly, explains the invariant, and extends the discussion (streaming input,
  inserting one new interval into an already merged list in O(n)).
