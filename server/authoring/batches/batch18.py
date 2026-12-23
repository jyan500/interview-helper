"""Batch 18: the last plain Medium problems, plus two sorting problems. See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-dota2-senate",
        "title": "Senate Voting Rounds",
        "text": "senate is a string of 'R' (Radiant) and 'D' (Dire) senators, who act in order, round after round. On "
                "their turn, a senator who still has voting rights takes away the rights of the next opposing senator "
                "who would act after them (wrapping around to the start); a senator without rights is skipped. Voting "
                "ends when only one party has senators with rights, and that party wins. Return \"Radiant\" or "
                "\"Dire\".",
        "signature": "predictPartyVictory(senate: string) -> string",
        "constraints": ["1 <= senate.length <= 10^4", "senate contains only 'R' and 'D'"],
        "examples": [
            {"input": {"senate": "RRDDD"},
             "explanation": "The two R senators remove the first two D senators, the last D removes one R, and the "
                            "remaining R removes that D."},
            {"input": {"senate": "DR"}, "explanation": "D acts first and removes R."},
        ],
        "compare": "exact",
        "solve": """
            from collections import deque

            def solve(senate):
                n = len(senate)
                radiant = deque(i for i, s in enumerate(senate) if s == 'R')
                dire = deque(i for i, s in enumerate(senate) if s == 'D')
                while radiant and dire:
                    r, d = radiant.popleft(), dire.popleft()
                    if r < d:
                        radiant.append(r + n)
                    else:
                        dire.append(d + n)
                return 'Radiant' if radiant else 'Dire'
        """,
        "brute": """
            def solve(senate):
                active = list(senate)
                alive = [True] * len(active)
                while True:
                    for i in range(len(active)):
                        if not alive[i]:
                            continue
                        parties = {active[k] for k in range(len(active)) if alive[k]}
                        if len(parties) == 1:
                            return 'Radiant' if active[i] == 'R' else 'Dire'
                        k = (i + 1) % len(active)
                        while not (alive[k] and active[k] != active[i]):
                            k = (k + 1) % len(active)
                        alive[k] = False
        """,
        "random_input": """
            def random_input(rng):
                return {'senate': ''.join(rng.choice('RD') for _ in range(rng.randint(1, 9)))}
        """,
        "brief": make_brief(
            "cb-dota2-senate", "Senate Voting Rounds",
            "Can the candidate simulate a round-based elimination with two queues of positions instead of rescanning "
            "the string.",
            ["**Keeps two queues of senator positions**, one per party.",
             "**Compares the front of each**: the earlier one removes the other and rejoins at position + n (the "
             "next round).",
             "**Explains why banning the next opponent is the best move.**",
             "**States O(n) time** (each senator is removed at most once)."],
            "removes the first opponent in the string rather than the next one in turn order; O(n^2) rescans.",
            "a correct simulation, possibly slower.",
            "the two-queue simulation with the + n trick explained.",
            "Simulate rounds directly over the string: O(n^2).",
            "Two queues of positions; the winner of each comparison rejoins at position + n. O(n).",
            "One senator; all one party; alternating parties.",
            "a correct but slower simulation.",
            "the two-queue simulation with a hint.",
            "the two-queue simulation unaided.",
        ),
    },
    {
        "slug": "cb-merge-triplets-to-form-target",
        "title": "Build a Target Triplet",
        "text": "triplets is a list of [a, b, c] triplets. In one operation you choose two triplets i and j and replace "
                "triplet j with [max(a_i, a_j), max(b_i, b_j), max(c_i, c_j)]. Return true if, after any number of "
                "operations, target appears as one of the triplets, and false otherwise.",
        "signature": "mergeTriplets(triplets: list of triples of integers, target: triple of integers) -> boolean",
        "constraints": ["1 <= triplets.length <= 10^5", "1 <= every value <= 1000"],
        "examples": [
            {"input": {"triplets": [[1, 3, 2], [2, 1, 1], [4, 3, 4]], "target": [2, 3, 2]},
             "explanation": "Merging [1, 3, 2] and [2, 1, 1] gives [2, 3, 2]; [4, 3, 4] is too big to use."},
            {"input": {"triplets": [[1, 2, 3], [3, 1, 1]], "target": [3, 2, 4]},
             "explanation": "No triplet has 4 as its third value, so it can never appear."},
        ],
        "compare": "exact",
        "solve": """
            def solve(triplets, target):
                found = [False, False, False]
                for triplet in triplets:
                    if all(v <= t for v, t in zip(triplet, target)):
                        for k in range(3):
                            if triplet[k] == target[k]:
                                found[k] = True
                return all(found)
        """,
        "brute": """
            def solve(triplets, target):
                # every triplet reachable by merging is the elementwise max of some non-empty subset
                states = set()
                for triplet in triplets:
                    t = tuple(triplet)
                    states |= {tuple(max(a, b) for a, b in zip(s, t)) for s in states} | {t}
                return tuple(target) in states
        """,
        "random_input": """
            def random_input(rng):
                return {'triplets': [[rng.randint(1, 3) for _ in range(3)] for _ in range(rng.randint(1, 5))],
                        'target': [rng.randint(1, 3) for _ in range(3)]}
        """,
        "brief": make_brief(
            "cb-merge-triplets-to-form-target", "Build a Target Triplet",
            "Can the candidate see that merging only takes maxima, so a triplet exceeding target anywhere is useless, "
            "and the rest just need to cover each target value.",
            ["**Discards triplets with any value above the target's.**",
             "**Checks that the remaining triplets hit each target coordinate exactly** somewhere.",
             "**Explains why merging all usable triplets gives the best result.**",
             "**States O(n) time.**"],
            "tries merge sequences; includes triplets that overshoot.",
            "a correct filter-and-cover greedy.",
            "the greedy with a clear argument about maxima.",
            "Every subset's elementwise maximum: exponential.",
            "Filter, then mark which coordinates are matched. O(n).",
            "A triplet equal to target; one coordinate never reachable; all triplets too big.",
            "the greedy with a hint.",
            "the greedy with its argument.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-valid-parenthesis-string",
        "title": "Brackets With Wildcards",
        "text": "s contains '(', ')' and '*'. Each '*' can stand for '(', for ')', or for nothing. Return true if some "
                "choice for the stars makes s a valid bracket string (every '(' closed by a later ')', and every ')' "
                "closing an earlier '('), and false otherwise.",
        "signature": "checkValidString(s: string) -> boolean",
        "constraints": ["1 <= s.length <= 100", "s contains only '(', ')' and '*'"],
        "examples": [
            {"input": {"s": "((*)"}, "explanation": "Reading the star as ')' closes both brackets."},
            {"input": {"s": "(*)("}, "explanation": "Nothing after the last '(' can close it."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                low = high = 0
                for character in s:
                    if character == '(':
                        low, high = low + 1, high + 1
                    elif character == ')':
                        low, high = low - 1, high - 1
                    else:
                        low, high = low - 1, high + 1
                    if high < 0:
                        return False
                    low = max(low, 0)
                return low == 0
        """,
        "brute": """
            from itertools import product

            def solve(s):
                stars = [i for i, c in enumerate(s) if c == '*']
                for choice in product(('(', ')', ''), repeat=len(stars)):
                    chars = list(s)
                    for i, c in zip(stars, choice):
                        chars[i] = c
                    depth = 0
                    for c in chars:
                        depth += 1 if c == '(' else -1 if c == ')' else 0
                        if depth < 0:
                            break
                    else:
                        if depth == 0:
                            return True
                return False
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('()*') for _ in range(rng.randint(1, 8)))}
        """,
        "brief": make_brief(
            "cb-valid-parenthesis-string", "Brackets With Wildcards",
            "Can the candidate track the range of possible open-bracket counts instead of branching on every star.",
            ["**Tracks low and high open counts**: '(' raises both, ')' lowers both, '*' widens the range.",
             "**Fails if high goes negative**; clamps low at 0; succeeds if low ends at 0.",
             "**Or uses two stacks** (opens and stars by index) or a DP.",
             "**States O(n) time, O(1) space** for the range method."],
            "treats '*' as one fixed bracket; tries all 3^k choices without improvement.",
            "a correct DP or two-stack solution.",
            "the low/high range method with its reasoning.",
            "Try every choice for every star: O(3^k x n).",
            "Track the range of possible open counts. O(n) time, O(1) space.",
            "Only stars (true); a ')' first (false); stars before an unmatched '('.",
            "a correct but slower solution.",
            "the two-stack or range method with a hint.",
            "the range method unaided.",
        ),
    },
    {
        "slug": "cb-insert-new-interval",
        "title": "Insert an Interval",
        "text": "intervals is a list of non-overlapping intervals [start, end] sorted by start. Insert newInterval, merge "
                "it with every interval it overlaps, and return the resulting sorted list of non-overlapping intervals. "
                "Intervals that touch overlap: [1, 3] and [3, 5] merge into [1, 5].",
        "signature": "insertInterval(intervals: list of pairs of integers, newInterval: pair of integers) -> list of "
                     "pairs of integers",
        "constraints": ["0 <= intervals.length <= 10^4", "0 <= start <= end <= 10^5",
                        "intervals is sorted by start and has no overlapping (or touching) intervals"],
        "examples": [
            {"input": {"intervals": [[1, 2], [5, 7], [9, 10]], "newInterval": [3, 5]},
             "explanation": "[3, 5] touches [5, 7] at 5, so they merge into [3, 7]."},
            {"input": {"intervals": [], "newInterval": [4, 6]}, "explanation": "The list was empty."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(intervals, newInterval):
                for a, b in zip(intervals, intervals[1:]):
                    if a[1] >= b[0]:
                        return 'intervals overlap, touch or are unsorted'
                return ''
        """,
        "solve": """
            def solve(intervals, newInterval):
                result, i = [], 0
                start, end = newInterval
                while i < len(intervals) and intervals[i][1] < start:
                    result.append(intervals[i])
                    i += 1
                while i < len(intervals) and intervals[i][0] <= end:
                    start, end = min(start, intervals[i][0]), max(end, intervals[i][1])
                    i += 1
                result.append([start, end])
                return result + intervals[i:]
        """,
        "brute": """
            def solve(intervals, newInterval):
                merged = []
                for start, end in sorted(intervals + [newInterval]):
                    if merged and start <= merged[-1][1]:
                        merged[-1][1] = max(merged[-1][1], end)
                    else:
                        merged.append([start, end])
                return merged
        """,
        "random_input": """
            def random_input(rng):
                intervals, position = [], 0
                for _ in range(rng.randint(0, 4)):
                    start = position + rng.randint(1, 3)
                    end = start + rng.randint(0, 2)
                    intervals.append([start, end])
                    position = end
                start = rng.randint(0, position + 2)
                return {'intervals': intervals, 'newInterval': [start, start + rng.randint(0, 4)]}
        """,
        "brief": make_brief(
            "cb-insert-new-interval", "Insert an Interval",
            "Can the candidate use the sorted input to insert in one pass: copy the intervals before, merge the "
            "overlapping ones, copy the rest.",
            ["**Three phases**: intervals ending before the new one; overlapping intervals merged into it; the rest.",
             "**Applies the touching rule** (end >= start merges).",
             "**States O(n) time**, versus O(n log n) if re-sorting and merging."],
            "re-sorts and merges without using the sorted input; misses touching intervals.",
            "a correct one-pass insert, or sort-and-merge with complexity.",
            "the three-phase one pass with the boundary rule traced.",
            "Append and run a full merge: O(n log n).",
            "One pass in three phases. O(n) time.",
            "Empty list; new interval before all or after all; covering every interval; touching endpoints.",
            "a correct sort-and-merge.",
            "the one-pass insert unaided.",
            "all of Mid quickly, plus a binary search for the insertion point.",
        ),
    },
    {
        "slug": "cb-non-overlapping-intervals",
        "title": "Fewest Intervals to Remove",
        "text": "Given a list of intervals [start, end], return the fewest intervals to remove so that no two of the "
                "remaining intervals overlap. Intervals that only touch, like [1, 2] and [2, 3], do not overlap.",
        "signature": "eraseOverlapIntervals(intervals: list of pairs of integers) -> integer",
        "constraints": ["1 <= intervals.length <= 10^5", "-5 * 10^4 <= start < end <= 5 * 10^4"],
        "examples": [
            {"input": {"intervals": [[1, 4], [2, 3], [3, 5]]},
             "explanation": "Removing [1, 4] leaves [2, 3] and [3, 5], which only touch."},
            {"input": {"intervals": [[1, 2], [3, 4]]}, "explanation": "They don't overlap, so nothing is removed."},
        ],
        "compare": "exact",
        "solve": """
            def solve(intervals):
                removed, last_end = 0, None
                for start, end in sorted(intervals, key=lambda interval: interval[1]):
                    if last_end is not None and start < last_end:
                        removed += 1
                    else:
                        last_end = end
                return removed
        """,
        "brute": """
            from itertools import combinations

            def solve(intervals):
                n = len(intervals)
                for keep in range(n, 0, -1):
                    for chosen in combinations(sorted(intervals), keep):
                        if all(a[1] <= b[0] for a, b in zip(chosen, chosen[1:])):
                            return n - keep
                return n
        """,
        "random_input": """
            def random_input(rng):
                intervals = []
                for _ in range(rng.randint(1, 6)):
                    start = rng.randint(0, 8)
                    intervals.append([start, start + rng.randint(1, 4)])
                return {'intervals': intervals}
        """,
        "brief": make_brief(
            "cb-non-overlapping-intervals", "Fewest Intervals to Remove",
            "Can the candidate apply the interval-scheduling greedy (keep the interval that ends first) and justify "
            "it.",
            ["**Sorts by end time** and keeps an interval whenever it starts at or after the last kept end.",
             "**Counts the rest as removals.**",
             "**Explains why ending first is optimal** (it leaves the most room).",
             "**Applies the touching rule** and states O(n log n)."],
            "sorts by start and keeps the first; removes the longest interval greedily without proof.",
            "the end-time greedy, correct.",
            "the greedy with the exchange argument.",
            "Try every subset to keep: exponential.",
            "Sort by end, keep greedily. O(n log n).",
            "No overlaps (0); all identical; one interval covering the rest.",
            "a greedy with a hint.",
            "the end-time greedy with justification.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-insert-greatest-common-divisors-in-linked-list",
        "title": "Insert GCDs Between List Nodes",
        "text": "Given the head of a linked list of positive integers, insert between every two neighboring nodes a new "
                "node holding their greatest common divisor, and return the head.",
        "signature": "insertGcds(head: head node of a linked list) -> head node of the list",
        "constraints": ["The examples write a linked list as its values from head to tail",
                        "The list has between 1 and 5000 nodes", "1 <= node value <= 1000"],
        "examples": [
            {"input": {"head": [12, 8, 5]},
             "explanation": "gcd(12, 8) = 4 goes between 12 and 8, and gcd(8, 5) = 1 between 8 and 5."},
            {"input": {"head": [7]}, "explanation": "A single node has no neighbor, so nothing is inserted."},
        ],
        "compare": "exact",
        "solve": """
            from math import gcd

            def solve(head):
                result = [head[0]]
                for value in head[1:]:
                    result.append(gcd(result[-1], value))
                    result.append(value)
                return result
        """,
        "brute": """
            def solve(head):
                def divisor(a, b):
                    return max(d for d in range(1, min(a, b) + 1) if a % d == 0 and b % d == 0)
                result = []
                for i, value in enumerate(head):
                    if i:
                        result.append(divisor(head[i - 1], value))
                    result.append(value)
                return result
        """,
        "random_input": """
            def random_input(rng):
                return {'head': [rng.randint(1, 60) for _ in range(rng.randint(1, 6))]}
        """,
        "brief": make_brief(
            "cb-insert-greatest-common-divisors-in-linked-list", "Insert GCDs Between List Nodes",
            "Can the candidate insert nodes while walking a list, and compute a gcd with Euclid's algorithm.",
            ["**Walks the list**, inserting a new node after each node except the last.",
             "**Advances past the inserted node** so it isn't processed again.",
             "**Implements Euclid's gcd** (or uses the library and knows how it works).",
             "**States O(n log V) time.**"],
            "re-processes inserted nodes (infinite loop); computes gcd by trying every divisor without discussion.",
            "a correct insertion with a gcd.",
            "clean insertion with Euclid's algorithm explained.",
            "Build a new list, finding each gcd by trial division.",
            "One pass inserting gcd nodes; Euclid's algorithm. O(n log V).",
            "A single node; equal neighbors; coprime neighbors.",
            "a correct insertion.",
            "the insertion with Euclid's algorithm.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-pow-x-n",
        "title": "Raise to a Power",
        "text": "Given a number x and an integer n (which may be negative), return x raised to the power n, rounded to 5 "
                "decimal places. Aim for O(log |n|) multiplications rather than |n|.",
        "signature": "myPow(x: number, n: integer) -> number",
        "constraints": ["-100 < x < 100", "-2^31 <= n <= 2^31 - 1", "x is not 0 when n < 0",
                        "-10^4 <= x^n <= 10^4"],
        "examples": [
            {"input": {"x": 3, "n": 4}, "explanation": "3 * 3 * 3 * 3 = 81."},
            {"input": {"x": 2.5, "n": -1}, "explanation": "2.5 to the power -1 is 1 / 2.5 = 0.4."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(x, n):
                if n < 0 and x == 0:
                    return 'zero to a negative power'
                return '' if abs(x ** n) <= 10 ** 4 else 'result out of range'
        """,
        "solve": """
            def solve(x, n):
                base, exponent, result = x, abs(n), 1.0
                while exponent:
                    if exponent & 1:
                        result *= base
                    base *= base
                    exponent >>= 1
                return round(1 / result if n < 0 else result, 5)
        """,
        "brute": """
            def solve(x, n):
                result = 1.0
                for _ in range(abs(n)):
                    result *= x
                return round(1 / result if n < 0 else result, 5)
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    x = rng.choice([rng.randint(-5, 5), rng.choice([-2.5, -0.5, 0.5, 1.5, 2.5])])
                    n = rng.randint(-6, 8)
                    if (x != 0 or n >= 0) and abs(x ** n) <= 10 ** 4:
                        return {'x': x, 'n': n}
        """,
        "brief": make_brief(
            "cb-pow-x-n", "Raise to a Power",
            "Can the candidate implement fast exponentiation by squaring and handle negative exponents.",
            ["**Squares the base and halves the exponent**, multiplying in the base when the bit is set.",
             "**Handles negative n** with 1 / x^|n|, and the overflow of -2^31 when negated in fixed-width types.",
             "**States O(log |n|) multiplications.**",
             "**Iterative or recursive.**"],
            "multiplies |n| times (times out for 2^31); mishandles negative n.",
            "a correct recursive or iterative fast power.",
            "the iterative version with the negative and -2^31 edge cases explained.",
            "Multiply x by itself |n| times: O(|n|).",
            "Exponentiation by squaring. O(log |n|).",
            "n = 0 (1); negative n; x = 1 or -1 with huge n; n = -2^31.",
            "a correct power with a hint toward squaring.",
            "fast exponentiation unaided.",
            "all of Mid with the overflow edge case.",
        ),
    },
    {
        "slug": "cb-multiply-strings",
        "title": "Multiply Numbers Given as Strings",
        "text": "Given two non-negative integers as decimal strings, return their product as a decimal string, without "
                "converting the inputs to built-in integers or using big-number libraries.",
        "signature": "multiply(num1: string, num2: string) -> string",
        "constraints": ["1 <= num1.length, num2.length <= 200", "Both contain only digits",
                        "No leading zeros except for the number 0 itself"],
        "examples": [
            {"input": {"num1": "12", "num2": "34"}, "explanation": "12 * 34 = 408."},
            {"input": {"num1": "0", "num2": "987"}, "explanation": "Anything times 0 is 0."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(num1, num2):
                for number in (num1, num2):
                    if len(number) > 1 and number[0] == '0':
                        return 'leading zero'
                return ''
        """,
        "solve": """
            def solve(num1, num2):
                digits = [0] * (len(num1) + len(num2))
                for i in range(len(num1) - 1, -1, -1):
                    for j in range(len(num2) - 1, -1, -1):
                        total = digits[i + j + 1] + (ord(num1[i]) - 48) * (ord(num2[j]) - 48)
                        digits[i + j + 1] = total % 10
                        digits[i + j] += total // 10
                text = ''.join(map(str, digits)).lstrip('0')
                return text or '0'
        """,
        "brute": """
            def solve(num1, num2):
                return str(int(num1) * int(num2))
        """,
        "random_input": """
            def random_input(rng):
                def number():
                    if rng.random() < 0.15:
                        return '0'
                    return str(rng.randint(1, 9)) + ''.join(rng.choice('0123456789') for _ in range(rng.randint(0, 5)))
                return {'num1': number(), 'num2': number()}
        """,
        "brief": make_brief(
            "cb-multiply-strings", "Multiply Numbers Given as Strings",
            "Can the candidate implement grade-school multiplication with a digit array indexed by position.",
            ["**Multiplies every digit pair**, adding into position i + j + 1 of an m + n array, and carrying.",
             "**Strips leading zeros**, keeping '0' for a zero product.",
             "**Avoids converting to integers.**",
             "**States O(m x n) time**; may mention Karatsuba for very large inputs."],
            "converts to integers; adds partial products as strings inefficiently with errors.",
            "a correct digit-array multiplication.",
            "the position-indexed array with carries explained and zero handling.",
            "Add shifted partial products as strings: O(m x n) with more overhead.",
            "Digit array of length m + n with carries. O(m x n).",
            "A zero factor; '1'; long inputs; many carries (999 * 999).",
            "a correct multiplication with help.",
            "the digit-array method unaided.",
            "all of Mid plus Karatsuba's idea.",
        ),
    },
    {
        "slug": "cb-sort-an-array",
        "title": "Sort a List Yourself",
        "text": "Given a list of integers nums, return it sorted in non-decreasing order, in O(n log n) time, without "
                "using a built-in sort function.",
        "signature": "sortArray(nums: list of integers) -> list of integers",
        "constraints": ["1 <= nums.length <= 5 * 10^4", "-5 * 10^4 <= nums[i] <= 5 * 10^4"],
        "examples": [
            {"input": {"nums": [4, 1, 3, 1]}, "explanation": "The two 1s come first, then 3 and 4."},
            {"input": {"nums": [-2, 0, -5]}, "explanation": "-5 is the smallest, then -2, then 0."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                def merge_sort(values):
                    if len(values) <= 1:
                        return values
                    middle = len(values) // 2
                    left, right = merge_sort(values[:middle]), merge_sort(values[middle:])
                    merged, i, j = [], 0, 0
                    while i < len(left) and j < len(right):
                        if left[i] <= right[j]:
                            merged.append(left[i])
                            i += 1
                        else:
                            merged.append(right[j])
                            j += 1
                    return merged + left[i:] + right[j:]
                return merge_sort(nums)
        """,
        "brute": """
            def solve(nums):
                return sorted(nums)
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-9, 9) for _ in range(rng.randint(1, 10))]}
        """,
        "brief": make_brief(
            "cb-sort-an-array", "Sort a List Yourself",
            "Can the candidate implement an O(n log n) sort correctly and discuss the trade-offs between merge sort, "
            "heap sort and quicksort.",
            ["**Implements merge sort, heap sort or quicksort** correctly.",
             "**Knows the trade-offs**: merge sort is stable with O(n) extra space; heap sort is in place, not "
             "stable; quicksort averages O(n log n) but needs random pivots to avoid O(n^2).",
             "**Handles duplicates and negatives.**",
             "**Mentions counting sort** for the bounded value range."],
            "an O(n^2) sort (bubble, insertion) presented as fine; quicksort with a fixed pivot and no discussion.",
            "a correct O(n log n) sort with complexity.",
            "a correct sort with the trade-offs explained and counting sort noted.",
            "Insertion sort: O(n^2).",
            "Merge sort (or heap sort). O(n log n) time.",
            "All equal values; already sorted; reverse sorted.",
            "a correct O(n log n) sort with help.",
            "a correct sort with trade-offs.",
            "all of Mid plus counting or radix sort for bounded values.",
        ),
    },
    {
        "slug": "cb-sort-colors",
        "title": "Sort Three Colors in One Pass",
        "text": "nums holds only 0s, 1s and 2s (three colors). Sort it in place in one pass with O(1) extra memory, "
                "without a library sort, and return it.",
        "signature": "sortColors(nums: list of integers) -> list of integers",
        "constraints": ["1 <= nums.length <= 300", "nums[i] is 0, 1 or 2"],
        "examples": [
            {"input": {"nums": [1, 2, 0, 1]}, "explanation": "The 0 comes first, then both 1s, then the 2."},
            {"input": {"nums": [2, 0]}, "explanation": "The 0 and the 2 swap."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                low, middle, high = 0, 0, len(nums) - 1
                while middle <= high:
                    if nums[middle] == 0:
                        nums[low], nums[middle] = nums[middle], nums[low]
                        low += 1
                        middle += 1
                    elif nums[middle] == 1:
                        middle += 1
                    else:
                        nums[middle], nums[high] = nums[high], nums[middle]
                        high -= 1
                return nums
        """,
        "brute": """
            def solve(nums):
                return [0] * nums.count(0) + [1] * nums.count(1) + [2] * nums.count(2)
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 2) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-sort-colors", "Sort Three Colors in One Pass",
            "Can the candidate implement the Dutch national flag partition with three pointers, getting the swap "
            "rules right.",
            ["**Three pointers**: everything before low is 0, after high is 2, and middle scans.",
             "**Swapping a 2 doesn't advance middle** (the swapped-in value is unchecked).",
             "**Contrasts with counting sort** (two passes).",
             "**States O(n) time, O(1) space.**"],
            "a library sort; counting in two passes presented as one pass; advancing middle after a swap with high.",
            "counting sort in two passes, or a correct three-pointer pass.",
            "the three-pointer pass with the invariant and the no-advance rule explained.",
            "Count each color, then rewrite: two passes, O(n).",
            "Dutch national flag partition. One pass, O(1) space.",
            "All one color; already sorted; reverse sorted.",
            "counting sort.",
            "the three-pointer pass with a hint.",
            "the pass unaided with the invariant.",
        ),
    },
]
