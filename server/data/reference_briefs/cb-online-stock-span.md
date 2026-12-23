# Reference brief — cb-online-stock-span: "Stock Price Span"

## What this question is really testing
Can the candidate apply a monotonic stack online, collapsing earlier days' spans so each price is popped once.

## Concept anchors (demonstrated capability, not keywords)
- **Keeps a decreasing stack of (price, span).**
- **Pops every price at most today's**, adding their spans to today's.
- **Explains amortized O(1)** per call.
- **Handles equal prices** (they count).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** scans back over all previous prices each day; uses strict comparison.
- **Good (3–4):** a correct monotonic stack.
- **Great (5):** the stack with the amortized argument and equal prices handled.

## Brute-force approach
Scan back over previous prices each day: O(n) per call.

## Optimal approach
Monotonic stack of (price, span). Amortized O(1) per call.

## Edge cases a strong answer handles
Increasing prices (spans grow); decreasing prices (all 1); equal prices.

## Leveling bands
- **Entry:** a correct but slower solution.
- **Mid:** the monotonic stack with a hint.
- **Senior:** the stack unaided with the amortized argument.
