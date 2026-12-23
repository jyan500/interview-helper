# Reference brief — cb-simplify-path: "Simplify a File Path"

## What this question is really testing
Can the candidate tokenize a path and use a stack of directory names, handling every special case.

## Concept anchors (demonstrated capability, not keywords)
- **Splits on '/'** and ignores empty parts and '.'.
- **Pops for '..'** only when the stack isn't empty.
- **Treats other names, including '...', as directories.**
- **Joins with '/' and handles the root**; states O(n) time.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** string replacement hacks that break on '...'; '..' at the root crashing or going 'above' it.
- **Good (3–4):** a correct stack solution.
- **Great (5):** the stack solution with every edge case traced.

## Brute-force approach
Process the path character by character, building names.

## Optimal approach
Split, then a stack of names. O(n) time and space.

## Edge cases a strong answer handles
The root alone; trailing slash; '..' at the root; '...'; repeated slashes.

## Leveling bands
- **Entry:** a correct stack solution.
- **Mid:** the stack solution with all cases.
- **Senior:** all of Mid quickly.
