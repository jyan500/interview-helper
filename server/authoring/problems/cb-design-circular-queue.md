# Reference brief — cb-design-circular-queue: "Design a Circular Queue"

## What this question is really testing
Can the candidate implement a ring buffer with a head index and a count, wrapping with modulo.

## Concept anchors (demonstrated capability, not keywords)
- **Fixed array plus head index and count** (or head and tail with one slot kept empty).
- **Computes the tail as (head + count) % k** and wraps on dequeue.
- **Distinguishes empty from full** cleanly.
- **O(1) per operation.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** shifts elements on dequeue; can't tell full from empty with only head and tail.
- **Good (3–4):** a correct ring buffer.
- **Great (5):** a ring buffer with the full/empty distinction explained.

## Brute-force approach
A list with pop from the front: O(n) dequeue.

## Optimal approach
Ring buffer with head and count. O(1) per operation.

## Edge cases a strong answer handles
k = 1; filling and emptying repeatedly so the indices wrap; operations on an empty queue.

## Leveling bands
- **Entry:** a working design, maybe with shifting.
- **Mid:** the ring buffer unaided.
- **Senior:** all of Mid plus thread-safety considerations.
