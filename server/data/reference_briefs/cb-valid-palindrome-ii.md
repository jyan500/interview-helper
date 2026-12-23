# Reference brief — cb-valid-palindrome-ii: "Palindrome With One Deletion"

## What this question is really testing
Can the candidate extend the two-pointer palindrome check with a single branch at the first mismatch, instead of trying every deletion.

## Concept anchors (demonstrated capability, not keywords)
- **Moves two pointers inward until the first mismatch**, then checks the two remaining options (skip left or skip right).
- **Explains why only those two options matter.**
- **States O(n) time and O(1) space.**
- **Doesn't over-branch** (only one deletion is allowed, so no recursion beyond one level).

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** tries every deletion with a full palindrome check (O(n^2)) and stops there; or skips only one side at the mismatch.
- **Good (3–4):** the single-mismatch branch, correct, with complexity.
- **Great (5):** the branch with a clear argument for why it suffices, clean helper, and traced examples.

## Brute-force approach
Try deleting each character and test the rest: O(n^2).

## Optimal approach
Two pointers; at the first mismatch return whether s[l+1..r] or s[l..r-1] is a palindrome. O(n) time, O(1) space.

## Edge cases a strong answer handles
Already a palindrome (true); the mismatch where only one of the two skips works ('abca' vs 'acba'); two characters.

## Leveling bands
- **Entry:** a correct solution, even the O(n^2) one with clear reasoning.
- **Mid:** the O(n) branch unaided.
- **Senior:** all of Mid, and can generalize to k deletions (recursion with a budget, or DP).
