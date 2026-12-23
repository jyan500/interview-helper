# Reference brief — cb-string-encode-and-decode: "Encode and Decode a List of Strings"

## What this question is really testing
Can the candidate design a framing scheme that survives any characters, typically a length prefix.

## Concept anchors (demonstrated capability, not keywords)
- **Explains why a plain separator fails** (it can appear inside a string).
- **Length-prefixes each string** (for example '4#neet'), reading the length up to the first '#' and then exactly that many characters.
- **Or escapes the separator** consistently.
- **Handles empty strings and an empty list.** O(total length).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** joins with a separator that can appear in the data; can't tell an empty list from one empty string.
- **Good (3–4):** a working length-prefix or escaping scheme.
- **Great (5):** the length-prefix scheme with the edge cases traced.

## Brute-force approach
Escape every special character, then join with a separator.

## Optimal approach
Length prefix plus a delimiter. O(total length).

## Edge cases a strong answer handles
Empty list; empty strings; strings containing digits and '#'.

## Leveling bands
- **Entry:** a working scheme with help.
- **Mid:** the length-prefix scheme unaided.
- **Senior:** all of Mid plus a fixed-width binary length header.
