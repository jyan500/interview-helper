# Reference brief — cb-concatenation-of-array: "List Followed by Itself"

## What this question is really testing
A warm-up: can the candidate build an output list with correct indexing and state its complexity.

## Concept anchors (demonstrated capability, not keywords)
- **Places nums[i] at i and i + n**, or appends nums twice, without off-by-one errors.
- **States O(n) time and O(n) space** for the output.
- **Knows the language's built-in** (concatenation) and what it costs.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** index errors; returns a list of the wrong length.
- **Good (3–4):** a correct solution with complexity stated.
- **Great (5):** a correct solution, the index mapping explained, and a quick test on the examples.

## Brute-force approach
Append each value, then append each value again: O(n).

## Optimal approach
Allocate 2n slots and fill positions i and i + n in one pass. O(n) time and space.

## Edge cases a strong answer handles
A single element; repeated values.

## Leveling bands
- **Entry:** a correct solution.
- **Mid:** a correct solution quickly, with complexity.
- **Senior:** trivially correct; use the time to discuss in-place variants or memory.
