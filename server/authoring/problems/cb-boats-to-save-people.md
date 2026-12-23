# Reference brief — cb-boats-to-save-people: "Fewest Boats"

## What this question is really testing
Can the candidate justify a greedy pairing: sort, and pair the heaviest person with the lightest if they fit.

## Concept anchors (demonstrated capability, not keywords)
- **Sorts and uses two pointers**: the heaviest always boards; the lightest joins if the pair fits.
- **Argues the greedy**: if the lightest can't ride with the heaviest, nobody can.
- **States O(n log n) time.**

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** pairs neighbors in sorted order; tries to fit three people.
- **Good (3–4):** sort plus two pointers with complexity.
- **Great (5):** the greedy with an exchange argument for why it is optimal.

## Brute-force approach
Try every pairing: exponential.

## Optimal approach
Sort; pair heaviest with lightest when they fit. O(n log n).

## Edge cases a strong answer handles
Everyone at the limit (one boat each); all light people; a single person.

## Leveling bands
- **Entry:** the greedy with a hint.
- **Mid:** the greedy with its justification.
- **Senior:** all of Mid, plus a counting-sort speedup for small weights.
