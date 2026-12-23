# Reference brief — cb-meeting-schedule-ii: "Rooms Needed for Meetings"

## What this question is really testing
Can the candidate see that the answer is the maximum number of meetings in progress at once, and compute it with a heap of end times or a sweep over sorted starts and ends.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts by start and keeps a min-heap of end times**, reusing a room when the earliest end is at or before the new start.
- **Or sweeps sorted start and end times** with two pointers, counting in-progress meetings.
- **Applies the boundary rule** (an end at t frees the room for a start at t).
- **States O(n log n) time and O(n) space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** counts pairwise overlaps; checks only neighbors; gets the touching boundary wrong.
- **Good (3–4):** the heap or sweep, correct, with complexity.
- **Great (5):** either method with a clear reason it equals the peak concurrency, and the boundary traced.

## Brute-force approach
For each start time, count meetings in progress: O(n^2).

## Optimal approach
Sort by start; min-heap of end times; reuse the room if heap top <= start. Heap size is the answer. O(n log n) time, O(n) space.

## Edge cases a strong answer handles
Back-to-back meetings (one room); identical meetings; a single meeting; nested meetings.

## Leveling bands
- **Entry:** a heap or sweep after a hint.
- **Mid:** the heap or sweep unaided with the boundary right.
- **Senior:** both methods, plus assigning actual room numbers.
