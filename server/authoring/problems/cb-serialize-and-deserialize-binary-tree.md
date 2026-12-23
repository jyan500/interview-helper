# Reference brief — cb-serialize-and-deserialize-binary-tree: "Serialize and Deserialize a Binary Tree"

## What this question is really testing
Can the candidate design an unambiguous encoding that records missing children, and parse it back.

## Concept anchors (demonstrated capability, not keywords)
- **Records null markers** so the shape is recoverable (pre-order with '#', or level order).
- **Separates values unambiguously** (negative and multi-digit values).
- **Deserializes with a pointer or queue** matching the encoding order.
- **States O(n) for both directions.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** serializes only values (shape lost); in-order alone (ambiguous); digit-by-digit parsing errors.
- **Good (3–4):** a working pre-order or level-order codec.
- **Great (5):** a codec with the null-marker reasoning and an iterative parse for deep trees.

## Brute-force approach
Store values with explicit child positions (more space).

## Optimal approach
Pre-order with null markers, parsed recursively or with a stack. O(n).

## Edge cases a strong answer handles
Empty tree; negative values; a deep one-sided tree.

## Leveling bands
- **Entry:** a working codec with help on nulls.
- **Mid:** a codec unaided.
- **Senior:** all of Mid plus a compact or BST-specific encoding.
