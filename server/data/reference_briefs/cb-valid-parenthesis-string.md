# Reference brief — cb-valid-parenthesis-string: "Brackets With Wildcards"

## What this question is really testing
Can the candidate track the range of possible open-bracket counts instead of branching on every star.

## Concept anchors (demonstrated capability, not keywords)
- **Tracks low and high open counts**: '(' raises both, ')' lowers both, '*' widens the range.
- **Fails if high goes negative**; clamps low at 0; succeeds if low ends at 0.
- **Or uses two stacks** (opens and stars by index) or a DP.
- **States O(n) time, O(1) space** for the range method.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** treats '*' as one fixed bracket; tries all 3^k choices without improvement.
- **Good (3–4):** a correct DP or two-stack solution.
- **Great (5):** the low/high range method with its reasoning.

## Brute-force approach
Try every choice for every star: O(3^k x n).

## Optimal approach
Track the range of possible open counts. O(n) time, O(1) space.

## Edge cases a strong answer handles
Only stars (true); a ')' first (false); stars before an unmatched '('.

## Leveling bands
- **Entry:** a correct but slower solution.
- **Mid:** the two-stack or range method with a hint.
- **Senior:** the range method unaided.
