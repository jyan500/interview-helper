# Reference brief — cb-rotting-fruit: "Spoiling Fruit"

## What this question is really testing
Can the candidate model a spreading process as a multi-source BFS, where BFS levels are minutes, and handle the never-finishes case.

## Concept anchors (demonstrated capability, not keywords)
- **Seeds the queue with every spoiled fruit at once** (multi-source BFS), rather than one BFS per source.
- **Counts minutes by BFS level** and tracks the number of fresh fruit left.
- **Returns -1 when fresh fruit remains** after the queue empties, and 0 when none existed.
- **States O(rows x columns) time and space.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** runs a separate BFS from each spoiled fruit and takes a wrong combination; counts every processed cell as a minute; misses the -1 case.
- **Good (3–4):** a correct multi-source BFS with level counting and both special cases.
- **Great (5):** the multi-source BFS explained, with an off-by-one-free minute count and the fresh counter.

## Brute-force approach
Simulate minute by minute, scanning the whole grid each time: O((rows x columns)^2).

## Optimal approach
Multi-source BFS from all spoiled fruit, one level per minute, tracking fresh fruit left. O(rows x columns) time and space.

## Edge cases a strong answer handles
No fresh fruit (0); no spoiled fruit but some fresh (-1); unreachable fresh fruit behind empty cells (-1).

## Leveling bands
- **Entry:** the simulation or a BFS, correct.
- **Mid:** multi-source BFS unaided with both special cases.
- **Senior:** all of Mid, explaining why multi-source BFS is the same as adding a virtual source.
