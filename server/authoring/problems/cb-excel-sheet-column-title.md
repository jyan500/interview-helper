# Reference brief — cb-excel-sheet-column-title: "Spreadsheet Column Name"

## What this question is really testing
Can the candidate handle a base-26 system with no zero digit, which is where the off-by-one lives.

## Concept anchors (demonstrated capability, not keywords)
- **Recognizes bijective base 26**: digits run 1 to 26, not 0 to 25.
- **Subtracts 1 before each modulo and division**, and explains why.
- **Builds the letters in reverse** and states O(log n) time.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** plain base-26 conversion, giving wrong answers at Z and its multiples.
- **Good (3–4):** a correct conversion after fixing the off-by-one on a traced example.
- **Great (5):** the subtract-one conversion explained cleanly, with Z, AZ and ZZ traced.

## Brute-force approach
Count up from A, incrementing the name like an odometer: O(n).

## Optimal approach
Repeatedly take (n - 1) % 26 as the last letter and n = (n - 1) // 26. O(log n).

## Edge cases a strong answer handles
26 (Z); 27 (AA); 52 (AZ); 702 (ZZ).

## Leveling bands
- **Entry:** a correct conversion with help on the off-by-one.
- **Mid:** the conversion unaided.
- **Senior:** all of Mid, plus the reverse conversion.
