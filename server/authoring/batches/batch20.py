"""Batch 20: ten Medium problems, mostly backtracking with answers in any order. See write_batch.py for the shape.

Compare modes: "unordered_nested" where the answer is a collection of sets (subsets, combinations: the order inside each
doesn't matter), "unordered" where it's a collection of sequences (permutations, partitions, strings: the order inside
each is part of the answer)."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-subsets",
        "title": "All Subsets",
        "text": "Given a list of different integers nums, return every subset of it, including the empty subset and nums "
                "itself. Return the subsets in any order, with the values inside each in any order.",
        "signature": "subsets(nums: list of integers) -> list of lists of integers",
        "constraints": ["1 <= nums.length <= 10", "-10 <= nums[i] <= 10, all different"],
        "examples": [
            {"input": {"nums": [4, 7]}, "explanation": "The empty subset, 4 alone, 7 alone, and both."},
            {"input": {"nums": [0]}, "explanation": "The empty subset and 0 alone."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(nums):
                result = [[]]
                for value in nums:
                    result += [subset + [value] for subset in result]
                return result
        """,
        "brute": """
            def solve(nums):
                return [[nums[i] for i in range(len(nums)) if mask >> i & 1] for mask in range(1 << len(nums))]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': rng.sample(range(-5, 6), rng.randint(1, 5))}
        """,
        "brief": make_brief(
            "cb-subsets", "All Subsets",
            "Can the candidate enumerate the power set with backtracking, an iterative doubling, or bitmasks.",
            ["**Backtracking**: include or skip each value.",
             "**Or iterative doubling**: each value is added to every subset so far.",
             "**Or bitmasks** 0 to 2^n - 1.",
             "**States O(n x 2^n)** (output size)."],
            "misses the empty set; produces duplicates.",
            "a correct enumeration.",
            "two methods compared, with the output-size complexity.",
            "Bitmask enumeration: O(n x 2^n).",
            "Backtracking or doubling. O(n x 2^n) time and output.",
            "One value; negative values.",
            "a correct enumeration with help.",
            "backtracking unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-combination-target-sum-ii",
        "title": "Combinations Using Each Value Once",
        "text": "Given a list candidates (which may contain repeated values) and a target, return every combination of "
                "candidates that adds up to target, using each position at most once. Combinations with the same "
                "values count as the same, so list each only once. Return them in any order, with the values inside "
                "each in any order.",
        "signature": "combinationSum2(candidates: list of integers, target: integer) -> list of lists of integers",
        "constraints": ["1 <= candidates.length <= 100", "1 <= candidates[i] <= 50", "1 <= target <= 30"],
        "examples": [
            {"input": {"candidates": [3, 1, 3, 5, 1, 1], "target": 8},
             "explanation": "3 + 5, 1 + 1 + 3 + 3 and 1 + 1 + 1 + 5 each make 8, using each value no more often than "
                            "it appears."},
            {"input": {"candidates": [2], "target": 1}, "explanation": "2 alone is already too big."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(candidates, target):
                ordered = sorted(candidates)
                result, path = [], []
                def search(start, remaining):
                    if remaining == 0:
                        result.append(list(path))
                        return
                    for i in range(start, len(ordered)):
                        if i > start and ordered[i] == ordered[i - 1]:
                            continue
                        if ordered[i] > remaining:
                            break
                        path.append(ordered[i])
                        search(i + 1, remaining - ordered[i])
                        path.pop()
                search(0, target)
                return result
        """,
        "brute": """
            from itertools import combinations

            def solve(candidates, target):
                found = set()
                for size in range(1, len(candidates) + 1):
                    for combo in combinations(candidates, size):
                        if sum(combo) == target:
                            found.add(tuple(sorted(combo)))
                return [list(c) for c in found]
        """,
        "random_input": """
            def random_input(rng):
                return {'candidates': [rng.randint(1, 5) for _ in range(rng.randint(1, 8))], 'target': rng.randint(1, 10)}
        """,
        "brief": make_brief(
            "cb-combination-target-sum-ii", "Combinations Using Each Value Once",
            "Can the candidate backtrack over sorted candidates, moving to the next index after a pick and skipping "
            "equal values at the same depth to avoid duplicates.",
            ["**Sorts the candidates** so duplicates are adjacent.",
             "**Advances to i + 1 after picking** (each position used once).",
             "**Skips a value equal to the previous one at the same depth**, which removes duplicate combinations "
             "without a set.",
             "**Prunes** when the value exceeds the remaining target."],
            "produces duplicate combinations; reuses a position.",
            "correct backtracking, possibly de-duplicating with a set.",
            "the same-depth skip explained clearly, with pruning.",
            "Every subset, de-duplicated with a set of sorted tuples: O(2^n).",
            "Sorted backtracking with the same-depth duplicate skip. Exponential worst case, output-bound.",
            "No combination; many equal values; the target equal to one value.",
            "correct backtracking with a set.",
            "the duplicate skip unaided.",
            "all of Mid with a clear explanation of why the skip works.",
        ),
    },
    {
        "slug": "cb-combinations",
        "title": "All Combinations of k Numbers",
        "text": "Given integers n and k, return every combination of k different numbers chosen from 1 to n. Return the "
                "combinations in any order, with the numbers inside each in any order.",
        "signature": "combine(n: integer, k: integer) -> list of lists of integers",
        "constraints": ["1 <= n <= 20", "1 <= k <= n"],
        "examples": [
            {"input": {"n": 3, "k": 2}, "explanation": "The pairs from 1 to 3 are [1, 2], [1, 3] and [2, 3]."},
            {"input": {"n": 1, "k": 1}, "explanation": "Only [1]."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(n, k):
                result, path = [], []
                def search(start):
                    if len(path) == k:
                        result.append(list(path))
                        return
                    for value in range(start, n - (k - len(path)) + 2):
                        path.append(value)
                        search(value + 1)
                        path.pop()
                search(1)
                return result
        """,
        "brute": """
            from itertools import combinations

            def solve(n, k):
                return [list(c) for c in combinations(range(1, n + 1), k)]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 7)
                return {'n': n, 'k': rng.randint(1, n)}
        """,
        "brief": make_brief(
            "cb-combinations", "All Combinations of k Numbers",
            "Can the candidate generate combinations with a start index, and prune when too few numbers remain.",
            ["**Backtracking with a start index** so each combination is generated once.",
             "**Prunes** when the numbers left can't fill the combination.",
             "**States O(k x C(n, k))** for the output."],
            "generates permutations and de-duplicates; no start index.",
            "correct backtracking.",
            "backtracking with pruning and the output-size complexity.",
            "Filter all subsets of size k: O(2^n).",
            "Backtracking with a start index and pruning. O(k x C(n, k)).",
            "k = n (one combination); k = 1; n = 1.",
            "correct backtracking.",
            "backtracking with pruning.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-permutations",
        "title": "All Orderings",
        "text": "Given a list of different integers nums, return every ordering (permutation) of it, in any order.",
        "signature": "permute(nums: list of integers) -> list of lists of integers",
        "constraints": ["1 <= nums.length <= 6", "-10 <= nums[i] <= 10, all different"],
        "examples": [
            {"input": {"nums": [0, 1]}, "explanation": "0 then 1, and 1 then 0."},
            {"input": {"nums": [5]}, "explanation": "A single value has one ordering."},
        ],
        "compare": "unordered",
        "solve": """
            def solve(nums):
                result, path, used = [], [], [False] * len(nums)
                def search():
                    if len(path) == len(nums):
                        result.append(list(path))
                        return
                    for i, value in enumerate(nums):
                        if not used[i]:
                            used[i] = True
                            path.append(value)
                            search()
                            path.pop()
                            used[i] = False
                search()
                return result
        """,
        "brute": """
            from itertools import permutations

            def solve(nums):
                return [list(p) for p in permutations(nums)]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': rng.sample(range(-5, 6), rng.randint(1, 4))}
        """,
        "brief": make_brief(
            "cb-permutations", "All Orderings",
            "Can the candidate generate permutations with backtracking, tracking which values are used (or swapping "
            "in place).",
            ["**Backtracking with a used array**, or swapping values into position.",
             "**Undoes each choice** when returning.",
             "**States O(n x n!)**."],
            "produces duplicates or misses orderings; forgets to undo choices.",
            "correct backtracking.",
            "backtracking plus the in-place swap version.",
            "A library permutation generator.",
            "Backtracking with a used array. O(n x n!).",
            "One value; two values.",
            "correct backtracking with help.",
            "backtracking unaided.",
            "both versions quickly.",
        ),
    },
    {
        "slug": "cb-subsets-ii",
        "title": "All Subsets Without Repeats",
        "text": "Given a list nums that may contain repeated values, return every distinct subset (subsets with the same "
                "values count as the same), including the empty subset. Return them in any order, with the values "
                "inside each in any order.",
        "signature": "subsetsWithDup(nums: list of integers) -> list of lists of integers",
        "constraints": ["1 <= nums.length <= 10", "-10 <= nums[i] <= 10"],
        "examples": [
            {"input": {"nums": [3, 3, 1]},
             "explanation": "[], [1], [3], [1, 3], [3, 3] and [1, 3, 3]: the two 3s give no repeated subsets."},
            {"input": {"nums": [0]}, "explanation": "The empty subset and 0 alone."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(nums):
                ordered = sorted(nums)
                result, path = [], []
                def search(start):
                    result.append(list(path))
                    for i in range(start, len(ordered)):
                        if i > start and ordered[i] == ordered[i - 1]:
                            continue
                        path.append(ordered[i])
                        search(i + 1)
                        path.pop()
                search(0)
                return result
        """,
        "brute": """
            def solve(nums):
                found = {tuple(sorted(nums[i] for i in range(len(nums)) if mask >> i & 1))
                         for mask in range(1 << len(nums))}
                return [list(s) for s in found]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 3) for _ in range(rng.randint(1, 6))]}
        """,
        "brief": make_brief(
            "cb-subsets-ii", "All Subsets Without Repeats",
            "Can the candidate avoid duplicate subsets by sorting and skipping equal values at the same depth.",
            ["**Sorts first** so equal values are adjacent.",
             "**Skips a value equal to the previous one at the same depth.**",
             "**Or counts each value and chooses how many copies** to include.",
             "**States O(n x 2^n).**"],
            "de-duplicates with a set of unsorted lists (misses duplicates); produces repeated subsets.",
            "correct backtracking, possibly with a set of sorted tuples.",
            "the same-depth skip or the count-based method, explained.",
            "Every subset, de-duplicated by sorting: O(n x 2^n).",
            "Sorted backtracking with the duplicate skip. O(n x 2^n).",
            "All equal values; no duplicates; one value.",
            "a correct solution with a set.",
            "the duplicate skip unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-permutations-ii",
        "title": "All Distinct Orderings",
        "text": "Given a list nums that may contain repeated values, return every distinct ordering of it (orderings "
                "that look the same count once), in any order.",
        "signature": "permuteUnique(nums: list of integers) -> list of lists of integers",
        "constraints": ["1 <= nums.length <= 8", "-10 <= nums[i] <= 10"],
        "examples": [
            {"input": {"nums": [2, 2, 3]}, "explanation": "The 3 can go last, in the middle or first: three orderings."},
            {"input": {"nums": [4, 4]}, "explanation": "Swapping two equal values changes nothing, so there is one."},
        ],
        "compare": "unordered",
        "solve": """
            def solve(nums):
                counts = {}
                for value in nums:
                    counts[value] = counts.get(value, 0) + 1
                result, path = [], []
                def search():
                    if len(path) == len(nums):
                        result.append(list(path))
                        return
                    for value in counts:
                        if counts[value]:
                            counts[value] -= 1
                            path.append(value)
                            search()
                            path.pop()
                            counts[value] += 1
                search()
                return result
        """,
        "brute": """
            from itertools import permutations

            def solve(nums):
                return [list(p) for p in set(permutations(nums))]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 2) for _ in range(rng.randint(1, 5))]}
        """,
        "brief": make_brief(
            "cb-permutations-ii", "All Distinct Orderings",
            "Can the candidate generate permutations without duplicates, by counting values or by sorting and "
            "skipping equal unused neighbors.",
            ["**Backtracks over a count of each value**, so equal values are interchangeable.",
             "**Or sorts and skips** a value equal to the previous one when the previous isn't used.",
             "**States complexity** in terms of the number of distinct permutations."],
            "generates all n! and de-duplicates with a set, without acknowledging the cost.",
            "a correct solution, possibly with a set.",
            "the count-based backtracking or the skip rule, explained.",
            "All permutations, de-duplicated with a set: O(n x n!).",
            "Backtracking over value counts. Output-bound.",
            "All equal values (one ordering); all distinct; one value.",
            "a correct solution with a set.",
            "the count-based method unaided.",
            "all of Mid with the skip-rule explanation.",
        ),
    },
    {
        "slug": "cb-palindrome-partitioning",
        "title": "Split Into Palindromes",
        "text": "Given a string s, return every way to split it into pieces (in order, covering the whole string) where "
                "each piece reads the same forward and backward. Return the splits in any order; each split lists its "
                "pieces in order.",
        "signature": "partition(s: string) -> list of lists of strings",
        "constraints": ["1 <= s.length <= 16", "s contains only lowercase English letters"],
        "examples": [
            {"input": {"s": "aba"}, "explanation": "Either three single letters, or aba as one piece."},
            {"input": {"s": "z"}, "explanation": "A single letter is one palindrome."},
        ],
        "compare": "unordered",
        "solve": """
            def solve(s):
                result, path = [], []
                def search(start):
                    if start == len(s):
                        result.append(list(path))
                        return
                    for end in range(start + 1, len(s) + 1):
                        piece = s[start:end]
                        if piece == piece[::-1]:
                            path.append(piece)
                            search(end)
                            path.pop()
                search(0)
                return result
        """,
        "brute": """
            def solve(s):
                n = len(s)
                found = []
                for mask in range(1 << (n - 1)):
                    pieces, start = [], 0
                    for i in range(1, n):
                        if mask >> (i - 1) & 1:
                            pieces.append(s[start:i])
                            start = i
                    pieces.append(s[start:])
                    if all(p == p[::-1] for p in pieces):
                        found.append(pieces)
                return found
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('ab') for _ in range(rng.randint(1, 7)))}
        """,
        "brief": make_brief(
            "cb-palindrome-partitioning", "Split Into Palindromes",
            "Can the candidate backtrack over cut positions, extending only with palindromic pieces, and speed up "
            "the palindrome checks.",
            ["**Backtracks over the end of the next piece**, recursing only when the piece is a palindrome.",
             "**Precomputes palindromes** with a DP table to make checks O(1).",
             "**States O(n x 2^n)** in the worst case."],
            "checks only single letters or the whole string; produces invalid splits.",
            "correct backtracking.",
            "backtracking with the palindrome DP table.",
            "Try every set of cut positions: O(n x 2^n).",
            "Backtracking with a precomputed palindrome table. O(n x 2^n) worst case.",
            "All equal letters (2^(n-1) splits); a single letter; no repeated letters (one split).",
            "correct backtracking with help.",
            "backtracking unaided.",
            "all of Mid plus the DP table.",
        ),
    },
    {
        "slug": "cb-combinations-of-a-phone-number",
        "title": "Phone Keypad Letter Combinations",
        "text": "On a phone keypad, 2 is abc, 3 is def, 4 is ghi, 5 is jkl, 6 is mno, 7 is pqrs, 8 is tuv and 9 is wxyz. "
                "Given a string of digits from 2 to 9, return every string formed by choosing one letter for each digit, "
                "in order. Return them in any order, and return an empty list for an empty input.",
        "signature": "letterCombinations(digits: string) -> list of strings",
        "constraints": ["0 <= digits.length <= 4", "Each digit is from 2 to 9"],
        "examples": [
            {"input": {"digits": "34"}, "explanation": "Each of d, e and f pairs with each of g, h and i: 9 strings."},
            {"input": {"digits": ""}, "explanation": "No digits gives no strings."},
        ],
        "compare": "unordered",
        "solve": """
            def solve(digits):
                letters = {'2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl', '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'}
                if not digits:
                    return []
                result = ['']
                for digit in digits:
                    result = [prefix + letter for prefix in result for letter in letters[digit]]
                return result
        """,
        "brute": """
            from itertools import product

            def solve(digits):
                letters = {'2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl', '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'}
                if not digits:
                    return []
                return [''.join(p) for p in product(*(letters[d] for d in digits))]
        """,
        "random_input": """
            def random_input(rng):
                return {'digits': ''.join(rng.choice('23456789') for _ in range(rng.randint(0, 3)))}
        """,
        "brief": make_brief(
            "cb-combinations-of-a-phone-number", "Phone Keypad Letter Combinations",
            "Can the candidate generate a Cartesian product with backtracking or iterative building.",
            ["**Backtracks digit by digit**, or builds the list iteratively by appending each letter to each prefix.",
             "**Handles the empty input** (empty list, not a list with one empty string).",
             "**States O(4^n x n).**"],
            "returns [''] for empty input; nested loops hard-coded to a fixed length.",
            "a correct backtracking or iterative solution.",
            "either method with the empty case and complexity.",
            "A library Cartesian product.",
            "Backtracking or iterative building. O(4^n x n).",
            "Empty input; digits 7 and 9 (four letters); one digit.",
            "a correct solution.",
            "backtracking unaided with the empty case.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-partition-labels",
        "title": "Split So Letters Don't Repeat Across Parts",
        "text": "Given a string s, split it into as many parts as possible so that each letter appears in at most one "
                "part. Return the sizes of the parts, in order.",
        "signature": "partitionLabels(s: string) -> list of integers",
        "constraints": ["1 <= s.length <= 500", "s contains only lowercase English letters"],
        "examples": [
            {"input": {"s": "abacdc"},
             "explanation": "aba holds every a and b, and cdc holds every c and d."},
            {"input": {"s": "xyz"}, "explanation": "Every letter appears once, so each is its own part."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                last = {c: i for i, c in enumerate(s)}
                sizes, start, end = [], 0, 0
                for i, c in enumerate(s):
                    end = max(end, last[c])
                    if i == end:
                        sizes.append(end - start + 1)
                        start = i + 1
                return sizes
        """,
        "brute": """
            def solve(s):
                # try cut sets from the most parts down; the first valid one wins (parts in order)
                n = len(s)
                best = None
                for mask in range(1 << (n - 1)):
                    cuts = [i for i in range(1, n) if mask >> (i - 1) & 1]
                    bounds = [0] + cuts + [n]
                    parts = [s[a:b] for a, b in zip(bounds, bounds[1:])]
                    if all(not (set(p) & set(q)) for i, p in enumerate(parts) for q in parts[i + 1:]):
                        if best is None or len(parts) > len(best):
                            best = parts
                return [len(p) for p in best]
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('abcd') for _ in range(rng.randint(1, 9)))}
        """,
        "brief": make_brief(
            "cb-partition-labels", "Split So Letters Don't Repeat Across Parts",
            "Can the candidate record each letter's last position and extend the current part until it covers "
            "every letter in it.",
            ["**Records the last index of each letter.**",
             "**Extends the current part's end** to the furthest last index seen, cutting when the scan reaches it.",
             "**Explains why cutting as early as possible maximizes the number of parts.**",
             "**States O(n) time.**"],
            "cuts at each new letter; checks all cut sets.",
            "the last-index greedy, correct.",
            "the greedy with its argument.",
            "Try every set of cuts and keep the most parts: O(n x 2^n).",
            "Last-index greedy in one pass. O(n) time.",
            "One letter repeated; all distinct letters; one long part.",
            "the greedy with a hint.",
            "the greedy unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-rotate-matrix",
        "title": "Rotate a Square Matrix",
        "text": "Given an n by n matrix, rotate it 90 degrees clockwise in place, without allocating another matrix, and "
                "return it. After rotating, the first row holds what was the first column, read from bottom to top.",
        "signature": "rotateMatrix(matrix: list of lists of integers) -> list of lists of integers",
        "constraints": ["1 <= n <= 20", "-1000 <= matrix[r][c] <= 1000", "matrix is square"],
        "examples": [
            {"input": {"matrix": [[2, 9, 4], [7, 5, 3], [6, 1, 8]]},
             "explanation": "The first column, read bottom to top as 6, 7, 2, becomes the first row."},
            {"input": {"matrix": [[1, 2], [3, 4]]}, "explanation": "3 moves to the top left and 2 to the bottom right."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(matrix):
                return '' if all(len(row) == len(matrix) for row in matrix) else 'matrix is not square'
        """,
        "diagram": """
            def diagram(matrix):
                return draw_grid(matrix)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(matrix):
                n = len(matrix)
                for r in range(n):
                    for c in range(r + 1, n):
                        matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
                for row in matrix:
                    row.reverse()
                return matrix
        """,
        "brute": """
            def solve(matrix):
                n = len(matrix)
                return [[matrix[n - 1 - c][r] for c in range(n)] for r in range(n)]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 4)
                return {'matrix': [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]}
        """,
        "brief": make_brief(
            "cb-rotate-matrix", "Rotate a Square Matrix",
            "Can the candidate rotate in place, either by transposing then reversing rows, or by rotating four "
            "cells at a time layer by layer.",
            ["**Transpose, then reverse each row** (clockwise).",
             "**Or rotates groups of four cells** ring by ring with careful indices.",
             "**Uses O(1) extra space**; states O(n^2) time.",
             "**Knows the counter-clockwise variant** (reverse rows first, or reverse columns after)."],
            "allocates a new matrix despite the in-place rule; rotates the wrong direction.",
            "a correct in-place rotation.",
            "transpose-and-reverse explained, plus the four-cell method.",
            "Build a rotated copy: O(n^2) extra space.",
            "Transpose in place, then reverse each row. O(n^2) time, O(1) space.",
            "1 by 1; 2 by 2; odd sizes with a center cell.",
            "a correct rotation, maybe with a copy.",
            "in-place transpose-and-reverse.",
            "all of Mid plus the four-cell method.",
        ),
    },
]
