"""Batch 11: ten Medium problems (arrays, strings, a stack). See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

SUDOKU_VALID = [
    ["1", ".", ".", ".", ".", ".", ".", ".", "9"],
    [".", "2", ".", ".", ".", ".", ".", "8", "."],
    [".", ".", "3", ".", ".", ".", "7", ".", "."],
    [".", ".", ".", "4", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", "5", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", "6", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["9", ".", ".", ".", ".", ".", ".", ".", "1"],
]
SUDOKU_INVALID = [list(row) for row in SUDOKU_VALID]
SUDOKU_INVALID[1][4] = "2"

PROBLEMS = [
    {
        "slug": "cb-valid-sudoku",
        "title": "Check a Partial Sudoku",
        "text": "board is a 9 by 9 Sudoku grid where each cell holds a digit from \"1\" to \"9\" or \".\" for empty. "
                "Return true if the filled cells break no rule: no digit appears twice in any row, in any column, or "
                "in any of the nine 3 by 3 boxes. The board does not have to be solvable.",
        "signature": "isValidSudoku(board: list of 9 lists of 9 characters) -> boolean",
        "constraints": ["board is 9 by 9", "Each cell is a digit from \"1\" to \"9\" or \".\""],
        "examples": [
            {"input": {"board": SUDOKU_VALID},
             "explanation": "No row, column or box repeats a digit among its filled cells."},
            {"input": {"board": SUDOKU_INVALID}, "explanation": "The second row has two 2s."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(board):
                if len(board) != 9 or any(len(row) != 9 for row in board):
                    return 'board is not 9 by 9'
                return '' if all(cell in '.123456789' and len(cell) == 1 for row in board for cell in row) else 'bad cell'
        """,
        "diagram": """
            def diagram(board):
                return draw_grid(board)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(board):
                seen = set()
                for r in range(9):
                    for c in range(9):
                        digit = board[r][c]
                        if digit == '.':
                            continue
                        keys = (('row', r, digit), ('column', c, digit), ('box', r // 3, c // 3, digit))
                        if any(key in seen for key in keys):
                            return False
                        seen.update(keys)
                return True
        """,
        "brute": """
            def solve(board):
                groups = [[board[r][c] for c in range(9)] for r in range(9)]
                groups += [[board[r][c] for r in range(9)] for c in range(9)]
                groups += [[board[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)]
                           for br in (0, 3, 6) for bc in (0, 3, 6)]
                for group in groups:
                    digits = [cell for cell in group if cell != '.']
                    if len(digits) != len(set(digits)):
                        return False
                return True
        """,
        "random_input": """
            def random_input(rng):
                board = [['.'] * 9 for _ in range(9)]
                for _ in range(rng.randint(0, 14)):
                    board[rng.randrange(9)][rng.randrange(9)] = str(rng.randint(1, 9))
                return {'board': board}
        """,
        "brief": make_brief(
            "cb-valid-sudoku", "Check a Partial Sudoku",
            "Can the candidate check three kinds of groups in one pass with sets, getting the box index right.",
            ["**Tracks seen digits per row, column and box** with sets (or one set of tagged keys).",
             "**Computes the box index** as (r // 3, c // 3) or 3 * (r // 3) + c // 3.",
             "**Skips empty cells** and doesn't try to solve the puzzle.",
             "**States O(81) = O(1) time**, or O(n^2) for an n by n board."],
            "checks rows only; wrong box index; tries to solve the board.",
            "a correct one- or three-pass set solution.",
            "a single pass with clean box indexing and the generalization to n by n.",
            "Collect every row, column and box and check each for repeats.",
            "One pass with sets keyed by row, column and box. O(1) for a 9 by 9 board.",
            "An empty board; a duplicate only within a box; a duplicate in a column.",
            "a correct check of all three group kinds.",
            "a single pass with the box index explained.",
            "all of Mid quickly, plus bitmasks instead of sets.",
        ),
    },
    {
        "slug": "cb-longest-consecutive-sequence",
        "title": "Longest Run of Consecutive Values",
        "text": "Given an unsorted list of integers nums, return the length of the longest run of consecutive integers "
                "(like 3, 4, 5) whose values all appear in nums. Your solution must run in O(n) time.",
        "signature": "longestRun(nums: list of integers) -> integer",
        "constraints": ["0 <= nums.length <= 10^5", "-10^9 <= nums[i] <= 10^9"],
        "examples": [
            {"input": {"nums": [10, 5, 12, 3, 11, 4]}, "explanation": "3, 4, 5 and 10, 11, 12 are both runs of 3."},
            {"input": {"nums": [0, 0, -1]}, "explanation": "-1 and 0 form a run of 2; the repeated 0 counts once."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                values = set(nums)
                best = 0
                for value in values:
                    if value - 1 not in values:
                        length = 1
                        while value + length in values:
                            length += 1
                        best = max(best, length)
                return best
        """,
        "brute": """
            def solve(nums):
                ordered = sorted(set(nums))
                best = run = 0
                for i, value in enumerate(ordered):
                    run = run + 1 if i and value == ordered[i - 1] + 1 else 1
                    best = max(best, run)
                return best
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-6, 6) for _ in range(rng.randint(0, 9))]}
        """,
        "brief": make_brief(
            "cb-longest-consecutive-sequence", "Longest Run of Consecutive Values",
            "Can the candidate meet O(n) with a hash set by only counting runs from their first value.",
            ["**Puts the values in a set** for O(1) lookups.",
             "**Starts counting only at run starts** (value - 1 not present), which makes it O(n) overall.",
             "**Explains why** each value is visited a constant number of times.",
             "**Compares with sorting** (O(n log n))."],
            "sorts despite the O(n) requirement without discussion; counts from every value (O(n^2)).",
            "the set solution, possibly first counting from every value.",
            "the run-start set solution with the amortized argument.",
            "Sort and scan for runs: O(n log n).",
            "Hash set; extend runs only from values whose predecessor is missing. O(n).",
            "Empty list; duplicates; negative values; one long run.",
            "sorting, or the set with a hint.",
            "the O(n) set solution unaided.",
            "all of Mid plus a union-find alternative.",
        ),
    },
    {
        "slug": "cb-best-time-to-buy-and-sell-stock-ii",
        "title": "Best Profit With Many Trades",
        "text": "prices[i] is a stock's price on day i. You may buy and sell as many times as you like, but you can "
                "hold at most one share at a time; you may sell and buy again on the same day. Return the largest "
                "total profit.",
        "signature": "maxProfitManyTrades(prices: list of integers) -> integer",
        "constraints": ["1 <= prices.length <= 3 * 10^4", "0 <= prices[i] <= 10^4"],
        "examples": [
            {"input": {"prices": [3, 1, 4, 2, 6]},
             "explanation": "Buy at 1 and sell at 4, then buy at 2 and sell at 6: 3 + 4 = 7."},
            {"input": {"prices": [5, 4, 3]}, "explanation": "The price only falls, so no trade helps."},
        ],
        "compare": "exact",
        "solve": """
            def solve(prices):
                return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))
        """,
        "brute": """
            from functools import lru_cache

            def solve(prices):
                @lru_cache(maxsize=None)
                def best(day, holding):
                    if day == len(prices):
                        return 0
                    stay = best(day + 1, holding)
                    if holding:
                        return max(stay, prices[day] + best(day + 1, False))
                    return max(stay, -prices[day] + best(day + 1, True))
                return best(0, False)
        """,
        "random_input": """
            def random_input(rng):
                return {'prices': [rng.randint(0, 9) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-best-time-to-buy-and-sell-stock-ii", "Best Profit With Many Trades",
            "Can the candidate see that with unlimited trades every price rise can be captured, and justify it.",
            ["**Sums every positive day-to-day difference**, and explains why that equals the best set of trades.",
             "**Or uses a two-state DP** (holding / not holding).",
             "**States O(n) time and O(1) space.**"],
            "buys at the global minimum and sells at the global maximum only.",
            "the greedy or DP solution with complexity.",
            "the greedy with a proof (a long rise is the sum of its daily rises) and the DP as a check.",
            "Explore buy/sell choices per day with memoization: O(n).",
            "Add every positive difference between consecutive days. O(n) time, O(1) space.",
            "One day; falling prices; flat prices.",
            "the greedy or DP with a hint.",
            "the greedy with its justification.",
            "all of Mid plus the cooldown, fee and k-trade variants.",
        ),
    },
    {
        "slug": "cb-two-integer-sum-ii",
        "title": "Pair Sum in a Sorted List",
        "text": "Given a list numbers sorted in non-decreasing order and a target, return the 1-based positions [i, j], "
                "with i < j, of the two values that add up to target. Exactly one such pair exists. Use O(1) extra "
                "memory.",
        "signature": "pairInSorted(numbers: list of integers, target: integer) -> list of two integers",
        "constraints": ["2 <= numbers.length <= 3 * 10^4", "-1000 <= numbers[i], target <= 1000",
                        "numbers is sorted in non-decreasing order", "Exactly one pair of positions adds up to target"],
        "examples": [
            {"input": {"numbers": [2, 3, 7, 11], "target": 10},
             "explanation": "3 + 7 = 10, at positions 2 and 3 counting from 1."},
            {"input": {"numbers": [-3, -1, 0, 4], "target": 1}, "explanation": "-3 + 4 = 1, at positions 1 and 4."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(numbers, target):
                if numbers != sorted(numbers):
                    return 'numbers is not sorted'
                pairs = sum(1 for i in range(len(numbers)) for j in range(i + 1, len(numbers))
                            if numbers[i] + numbers[j] == target)
                return '' if pairs == 1 else 'not exactly one pair'
        """,
        "solve": """
            def solve(numbers, target):
                left, right = 0, len(numbers) - 1
                while left < right:
                    total = numbers[left] + numbers[right]
                    if total == target:
                        return [left + 1, right + 1]
                    if total < target:
                        left += 1
                    else:
                        right -= 1
        """,
        "brute": """
            def solve(numbers, target):
                for i in range(len(numbers)):
                    for j in range(i + 1, len(numbers)):
                        if numbers[i] + numbers[j] == target:
                            return [i + 1, j + 1]
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    numbers = sorted(rng.randint(-8, 8) for _ in range(rng.randint(2, 7)))
                    i, j = sorted(rng.sample(range(len(numbers)), 2))
                    target = numbers[i] + numbers[j]
                    pairs = sum(1 for a in range(len(numbers)) for b in range(a + 1, len(numbers))
                                if numbers[a] + numbers[b] == target)
                    if pairs == 1:
                        return {'numbers': numbers, 'target': target}
        """,
        "brief": make_brief(
            "cb-two-integer-sum-ii", "Pair Sum in a Sorted List",
            "Can the candidate use sortedness with two pointers instead of a hash map, and argue why moving a "
            "pointer never skips the answer.",
            ["**Starts pointers at both ends** and moves left up or right down depending on the sum.",
             "**Argues correctness**: if the sum is too small, the left value can't pair with anything to its "
             "right that is smaller than the current right.",
             "**Returns 1-based positions** and uses O(1) extra space.",
             "**States O(n) time.**"],
            "a hash map (ignores the O(1)-space requirement); 0-based positions.",
            "two pointers with complexity.",
            "two pointers with the correctness argument.",
            "Check every pair: O(n^2); or binary search per value: O(n log n).",
            "Two pointers from the ends. O(n) time, O(1) space.",
            "Negative values; the pair at the two ends; duplicates in the list.",
            "two pointers with a hint.",
            "two pointers with the argument.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-4sum",
        "title": "Quadruplets Reaching a Target",
        "text": "Given a list nums and a target, return every distinct set of four values, taken from four different "
                "positions, that adds up to target. Quadruplets with the same values count as the same, so list each "
                "only once. Return them in any order, with the values inside each in any order.",
        "signature": "fourSum(nums: list of integers, target: integer) -> list of lists of four integers",
        "constraints": ["1 <= nums.length <= 200", "-10^9 <= nums[i], target <= 10^9"],
        "examples": [
            {"input": {"nums": [2, 2, 2, 2, 2], "target": 8},
             "explanation": "Four of the 2s add up to 8, and that set of values counts once."},
            {"input": {"nums": [1, 2, 3, 4, -1, 0], "target": 6},
             "explanation": "Leaving out a pair that adds up to 3 (-1 and 4, 0 and 3, or 1 and 2) leaves four values "
                            "adding up to 6."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(nums, target):
                ordered = sorted(nums)
                n = len(ordered)
                found = []
                for a in range(n - 3):
                    if a and ordered[a] == ordered[a - 1]:
                        continue
                    for b in range(a + 1, n - 2):
                        if b > a + 1 and ordered[b] == ordered[b - 1]:
                            continue
                        left, right = b + 1, n - 1
                        while left < right:
                            total = ordered[a] + ordered[b] + ordered[left] + ordered[right]
                            if total < target:
                                left += 1
                            elif total > target:
                                right -= 1
                            else:
                                found.append([ordered[a], ordered[b], ordered[left], ordered[right]])
                                left += 1
                                while left < right and ordered[left] == ordered[left - 1]:
                                    left += 1
                                right -= 1
                return found
        """,
        "brute": """
            from itertools import combinations

            def solve(nums, target):
                return [list(q) for q in {tuple(sorted(c)) for c in combinations(nums, 4) if sum(c) == target}]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-3, 3) for _ in range(rng.randint(1, 8))], 'target': rng.randint(-4, 4)}
        """,
        "brief": make_brief(
            "cb-4sum", "Quadruplets Reaching a Target",
            "Can the candidate generalize 3Sum: fix two values, two-pointer the rest, and skip duplicates at every "
            "level.",
            ["**Sorts, fixes two indices, and runs two pointers** on the remainder.",
             "**Skips duplicate values at each of the four positions** so each quadruplet appears once.",
             "**States O(n^3) time**, and can describe the general k-sum recursion.",
             "**Mentions overflow** for sums of four large values in fixed-width languages."],
            "O(n^4) with a set of tuples and no improvement; duplicate quadruplets.",
            "sort plus two fixed indices plus two pointers, with de-duplication.",
            "the O(n^3) solution with clean duplicate skipping, the k-sum generalization, and overflow noted.",
            "Check every group of four and de-duplicate: O(n^4).",
            "Sort; two nested fixed indices; two pointers. O(n^3) time.",
            "Fewer than four values (none); all equal values; large values whose sum overflows 32 bits.",
            "sort and two pointers with help on duplicates.",
            "the O(n^3) solution unaided.",
            "all of Mid with the k-sum recursion.",
        ),
    },
    {
        "slug": "cb-boats-to-save-people",
        "title": "Fewest Boats",
        "text": "people[i] is the weight of person i. Each boat carries at most two people whose total weight is at "
                "most limit. Return the smallest number of boats that carries everyone.",
        "signature": "fewestBoats(people: list of integers, limit: integer) -> integer",
        "constraints": ["1 <= people.length <= 5 * 10^4", "1 <= people[i] <= limit <= 3 * 10^4"],
        "examples": [
            {"input": {"people": [3, 2, 2, 1], "limit": 3},
             "explanation": "1 and 2 share a boat, and the other 2 and the 3 each need their own."},
            {"input": {"people": [5, 1, 4, 2], "limit": 6}, "explanation": "5 with 1 and 4 with 2 fill two boats."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(people, limit):
                return '' if max(people) <= limit else 'someone is heavier than limit'
        """,
        "solve": """
            def solve(people, limit):
                ordered = sorted(people)
                light, heavy = 0, len(ordered) - 1
                boats = 0
                while light <= heavy:
                    if ordered[light] + ordered[heavy] <= limit:
                        light += 1
                    heavy -= 1
                    boats += 1
                return boats
        """,
        "brute": """
            from functools import lru_cache

            def solve(people, limit):
                @lru_cache(maxsize=None)
                def best(remaining):
                    if not remaining:
                        return 0
                    first, rest = remaining[0], remaining[1:]
                    options = [1 + best(rest)]
                    for i, other in enumerate(rest):
                        if first + other <= limit:
                            options.append(1 + best(rest[:i] + rest[i + 1:]))
                    return min(options)
                return best(tuple(sorted(people)))
        """,
        "random_input": """
            def random_input(rng):
                limit = rng.randint(1, 8)
                return {'people': [rng.randint(1, limit) for _ in range(rng.randint(1, 7))], 'limit': limit}
        """,
        "brief": make_brief(
            "cb-boats-to-save-people", "Fewest Boats",
            "Can the candidate justify a greedy pairing: sort, and pair the heaviest person with the lightest if "
            "they fit.",
            ["**Sorts and uses two pointers**: the heaviest always boards; the lightest joins if the pair fits.",
             "**Argues the greedy**: if the lightest can't ride with the heaviest, nobody can.",
             "**States O(n log n) time.**"],
            "pairs neighbors in sorted order; tries to fit three people.",
            "sort plus two pointers with complexity.",
            "the greedy with an exchange argument for why it is optimal.",
            "Try every pairing: exponential.",
            "Sort; pair heaviest with lightest when they fit. O(n log n).",
            "Everyone at the limit (one boat each); all light people; a single person.",
            "the greedy with a hint.",
            "the greedy with its justification.",
            "all of Mid, plus a counting-sort speedup for small weights.",
        ),
    },
    {
        "slug": "cb-longest-repeating-substring-with-replacement",
        "title": "Longest Same-Letter Run With Changes",
        "text": "Given a string s of uppercase letters and an integer k, you may change at most k characters of s to "
                "any other uppercase letter. Return the length of the longest substring that can be made of a single "
                "repeated letter.",
        "signature": "longestSameRun(s: string, k: integer) -> integer",
        "constraints": ["1 <= s.length <= 10^5", "s contains only uppercase English letters", "0 <= k <= s.length"],
        "examples": [
            {"input": {"s": "XYYXY", "k": 1},
             "explanation": "Changing the X in YYXY gives a run of four Ys."},
            {"input": {"s": "ABC", "k": 0}, "explanation": "With no changes every letter stands alone."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s, k):
                counts = {}
                left = best = top = 0
                for right, letter in enumerate(s):
                    counts[letter] = counts.get(letter, 0) + 1
                    top = max(top, counts[letter])
                    while right - left + 1 - top > k:
                        counts[s[left]] -= 1
                        left += 1
                    best = max(best, right - left + 1)
                return best
        """,
        "brute": """
            def solve(s, k):
                best = 0
                for i in range(len(s)):
                    for j in range(i, len(s)):
                        window = s[i:j + 1]
                        if len(window) - max(window.count(c) for c in set(window)) <= k:
                            best = max(best, len(window))
                return best
        """,
        "random_input": """
            def random_input(rng):
                s = ''.join(rng.choice('ABC') for _ in range(rng.randint(1, 9)))
                return {'s': s, 'k': rng.randint(0, len(s))}
        """,
        "brief": make_brief(
            "cb-longest-repeating-substring-with-replacement", "Longest Same-Letter Run With Changes",
            "Can the candidate keep a window valid by the rule 'window length minus its most common letter's count "
            "is at most k'.",
            ["**States the validity rule**: changes needed = length - count of the most frequent letter.",
             "**Slides a window** with letter counts, shrinking from the left when it becomes invalid.",
             "**Explains why the max count needn't decrease** when shrinking (the answer only improves with a "
             "larger max).",
             "**States O(n) time** (O(26n) if recomputing the max)."],
            "fixes the target letter in advance; checks every substring.",
            "a correct sliding window, recomputing the max over 26 letters.",
            "the window with the stale-maximum trick explained.",
            "Check every substring: O(n^2 x 26).",
            "Sliding window with letter counts and the window's most frequent count. O(n).",
            "k = 0; k equal to the length; all one letter.",
            "a sliding window with hints.",
            "a correct window unaided.",
            "all of Mid plus the stale-maximum argument.",
        ),
    },
    {
        "slug": "cb-minimum-size-subarray-sum",
        "title": "Shortest Subarray Reaching a Sum",
        "text": "Given a list of positive integers nums and a target, return the length of the shortest contiguous "
                "subarray whose sum is at least target, or 0 if there is none.",
        "signature": "shortestReaching(target: integer, nums: list of integers) -> integer",
        "constraints": ["1 <= target <= 10^9", "1 <= nums.length <= 10^5", "1 <= nums[i] <= 10^4"],
        "examples": [
            {"input": {"target": 8, "nums": [1, 4, 4, 2, 5]},
             "explanation": "4 + 4 = 8 takes two values, and no single value reaches 8."},
            {"input": {"target": 20, "nums": [1, 2, 3]}, "explanation": "Even all three add up to only 6."},
        ],
        "compare": "exact",
        "solve": """
            def solve(target, nums):
                left = total = 0
                best = None
                for right, value in enumerate(nums):
                    total += value
                    while total >= target:
                        length = right - left + 1
                        best = length if best is None else min(best, length)
                        total -= nums[left]
                        left += 1
                return best or 0
        """,
        "brute": """
            def solve(target, nums):
                for length in range(1, len(nums) + 1):
                    if any(sum(nums[i:i + length]) >= target for i in range(len(nums) - length + 1)):
                        return length
                return 0
        """,
        "random_input": """
            def random_input(rng):
                return {'target': rng.randint(1, 25), 'nums': [rng.randint(1, 8) for _ in range(rng.randint(1, 8))]}
        """,
        "brief": make_brief(
            "cb-minimum-size-subarray-sum", "Shortest Subarray Reaching a Sum",
            "Can the candidate use a variable sliding window, relying on all values being positive.",
            ["**Grows the window to the right and shrinks from the left** while the sum still reaches target.",
             "**Explains why positivity matters** (shrinking only lowers the sum).",
             "**States O(n) time**; may mention prefix sums plus binary search for O(n log n).",
             "**Returns 0** when no window qualifies."],
            "checks every subarray; returns a length when nothing reaches the target.",
            "the sliding window with complexity.",
            "the window with the positivity argument and the binary-search alternative.",
            "Check every subarray length: O(n^2).",
            "Sliding window. O(n) time, O(1) space.",
            "No qualifying subarray (0); a single value at least target; the whole array needed.",
            "a sliding window with hints.",
            "the window unaided.",
            "all of Mid plus why negatives break it.",
        ),
    },
    {
        "slug": "cb-find-k-closest-elements",
        "title": "K Closest Values",
        "text": "Given a sorted list arr, an integer k and a value x, return the k values of arr closest to x, sorted "
                "in increasing order. A value a is closer than b if |a - x| < |b - x|, or if they are equally far and "
                "a < b.",
        "signature": "kClosest(arr: list of integers, k: integer, x: integer) -> list of integers",
        "constraints": ["1 <= k <= arr.length <= 10^4", "arr is sorted in non-decreasing order",
                        "-10^4 <= arr[i], x <= 10^4"],
        "examples": [
            {"input": {"arr": [1, 3, 5, 8], "k": 2, "x": 4}, "explanation": "3 and 5 are each 1 away from 4."},
            {"input": {"arr": [1, 1, 2, 6, 7], "k": 3, "x": 6},
             "explanation": "6 and 7 are nearest, then 2 at a distance of 4."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(arr, k, x):
                return '' if arr == sorted(arr) and 1 <= k <= len(arr) else 'arr not sorted or k out of range'
        """,
        "solve": """
            def solve(arr, k, x):
                low, high = 0, len(arr) - k
                while low < high:
                    middle = (low + high) // 2
                    if x - arr[middle] > arr[middle + k] - x:
                        low = middle + 1
                    else:
                        high = middle
                return arr[low:low + k]
        """,
        "brute": """
            def solve(arr, k, x):
                return sorted(sorted(arr, key=lambda a: (abs(a - x), a))[:k])
        """,
        "random_input": """
            def random_input(rng):
                arr = sorted(rng.randint(-6, 6) for _ in range(rng.randint(1, 8)))
                return {'arr': arr, 'k': rng.randint(1, len(arr)), 'x': rng.randint(-8, 8)}
        """,
        "brief": make_brief(
            "cb-find-k-closest-elements", "K Closest Values",
            "Can the candidate find the left edge of a k-wide window by binary search, or shrink from both ends.",
            ["**Notices the answer is a contiguous window** of the sorted list.",
             "**Shrinks two pointers** from the ends (O(n)), or binary searches the window's start (O(log(n - k) + "
             "k)).",
             "**Applies the tie rule** (equal distance: the smaller value wins)."],
            "sorts by distance and forgets to re-sort; gets ties wrong.",
            "the two-pointer shrink or a heap with complexity.",
            "the binary search on the window start with the comparison explained.",
            "Sort by (distance, value), take k, sort again: O(n log n).",
            "Binary search the window's left edge. O(log(n - k) + k).",
            "x outside the range; duplicates; k equal to the length.",
            "a sort-based or two-pointer solution.",
            "the two-pointer shrink unaided.",
            "the binary search on the window start.",
        ),
    },
    {
        "slug": "cb-asteroid-collision",
        "title": "Colliding Asteroids",
        "text": "asteroids lists asteroids in a row. Each value's absolute value is its size, and its sign is its "
                "direction: positive moves right, negative moves left, all at the same speed. When two asteroids "
                "meet, the smaller one explodes; if they are the same size, both explode. Asteroids moving the same "
                "way never meet. Return the asteroids left after all collisions, in order.",
        "signature": "afterCollisions(asteroids: list of integers) -> list of integers",
        "constraints": ["2 <= asteroids.length <= 10^4", "-1000 <= asteroids[i] <= 1000, and none is 0"],
        "examples": [
            {"input": {"asteroids": [4, -4, 7, 2, -5]},
             "explanation": "4 and -4 destroy each other, and -5 destroys 2 but is destroyed by 7."},
            {"input": {"asteroids": [-2, -1, 1, 2]},
             "explanation": "The left-movers are already on the left, so nothing meets."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(asteroids):
                return '' if 0 not in asteroids else 'an asteroid has size 0'
        """,
        "solve": """
            def solve(asteroids):
                stack = []
                for asteroid in asteroids:
                    alive = True
                    while alive and asteroid < 0 and stack and stack[-1] > 0:
                        if stack[-1] < -asteroid:
                            stack.pop()
                        elif stack[-1] == -asteroid:
                            stack.pop()
                            alive = False
                        else:
                            alive = False
                    if alive:
                        stack.append(asteroid)
                return stack
        """,
        "brute": """
            def solve(asteroids):
                row = list(asteroids)
                changed = True
                while changed:
                    changed = False
                    for i in range(len(row) - 1):
                        a, b = row[i], row[i + 1]
                        if a > 0 and b < 0:
                            if a > -b:
                                row = row[:i + 1] + row[i + 2:]
                            elif a < -b:
                                row = row[:i] + row[i + 1:]
                            else:
                                row = row[:i] + row[i + 2:]
                            changed = True
                            break
                return row
        """,
        "random_input": """
            def random_input(rng):
                return {'asteroids': [rng.choice((-1, 1)) * rng.randint(1, 4) for _ in range(rng.randint(2, 8))]}
        """,
        "brief": make_brief(
            "cb-asteroid-collision", "Colliding Asteroids",
            "Can the candidate model collisions with a stack: only a left-mover meeting earlier right-movers can "
            "collide.",
            ["**Keeps survivors on a stack**; a left-mover fights right-movers on top until it loses, ties, or "
             "none remain.",
             "**Handles the three outcomes** (smaller explodes, equal both explode, larger survives).",
             "**Explains which pairs can meet** (right-mover before left-mover only).",
             "**States O(n) time** (each asteroid pushed and popped once)."],
            "collides neighbors regardless of direction; misses chain reactions.",
            "a correct stack simulation with complexity.",
            "the stack solution with the direction reasoning and amortized O(n).",
            "Repeatedly resolve the first colliding neighbor pair: O(n^2).",
            "Stack of survivors. O(n) time, O(n) space.",
            "Equal sizes; a large left-mover clearing many; nothing colliding.",
            "a correct simulation.",
            "the stack solution unaided.",
            "all of Mid quickly.",
        ),
    },
]
