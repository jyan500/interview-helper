"""Batch 9: the last plain Easy problems, plus four in-place Easy problems reframed to return their result. Two of
them (Remove Element, Remove Duplicates) were later moved back to LeetCode's form, return k and change nums in place,
so a typed language can declare them (2026-12-26); their examples still write the result as [k, first k values].
See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

GRID_DIAGRAM = """
    def diagram(matrix):
        return draw_grid(matrix)
"""

PROBLEMS = [
    {
        "slug": "cb-lemonade-change",
        "title": "Making Change at a Stand",
        "text": "Each lemonade costs 5. Customers arrive in the order of bills, and each pays with one bill of 5, 10 "
                "or 20. You start with no money and must give each customer exact change from the bills you have "
                "received so far. Return true if you can give every customer correct change, and false otherwise.",
        "signature": "canMakeChange(bills: list of integers) -> boolean",
        "constraints": ["1 <= bills.length <= 10^5", "bills[i] is 5, 10 or 20"],
        "examples": [
            {"input": {"bills": [5, 5, 5, 10, 20]},
             "explanation": "After three 5s, the 10 gets one 5 back, and the 20 gets the 10 and a 5."},
            {"input": {"bills": [5, 5, 10, 10, 20]},
             "explanation": "When the 20 arrives only two 10s are left, and 15 in change can't be made from them."},
        ],
        "compare": "exact",
        "solve": """
            def solve(bills):
                fives = tens = 0
                for bill in bills:
                    if bill == 5:
                        fives += 1
                    elif bill == 10:
                        if fives == 0:
                            return False
                        fives -= 1
                        tens += 1
                    else:
                        if tens and fives:
                            tens -= 1
                            fives -= 1
                        elif fives >= 3:
                            fives -= 3
                        else:
                            return False
                return True
        """,
        "brute": """
            def solve(bills):
                # every way of giving change, kept as the set of (fives, tens) reachable after each customer
                states = {(0, 0)}
                for bill in bills:
                    next_states = set()
                    for fives, tens in states:
                        if bill == 5:
                            next_states.add((fives + 1, tens))
                        elif bill == 10:
                            if fives >= 1:
                                next_states.add((fives - 1, tens + 1))
                        else:
                            if fives >= 1 and tens >= 1:
                                next_states.add((fives - 1, tens - 1))
                            if fives >= 3:
                                next_states.add((fives - 3, tens))
                    states = next_states
                    if not states:
                        return False
                return True
        """,
        "random_input": """
            def random_input(rng):
                return {'bills': [rng.choice((5, 5, 10, 20)) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-lemonade-change", "Making Change at a Stand",
            "Can the candidate simulate with counters and justify the greedy choice of giving a 10 before three 5s.",
            ["**Counts 5s and 10s** (20s are never given as change).",
             "**Prefers a 10 + 5 over three 5s** for a 20, and explains why 5s are more useful to keep.",
             "**States O(n) time and O(1) space.**"],
            "tracks only the total money; gives three 5s first and fails valid cases.",
            "a correct greedy simulation.",
            "the greedy with a clear argument for the 10-first choice.",
            "Track every possible (fives, tens) state after each customer.",
            "Greedy counters for 5s and 10s. O(n) time, O(1) space.",
            "The first customer paying 10 or 20; many 20s in a row; a 20 when only 5s are held.",
            "a correct simulation.",
            "the greedy with its justification.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-excel-sheet-column-title",
        "title": "Spreadsheet Column Name",
        "text": "Spreadsheet columns are named A, B, ..., Z, then AA, AB, ..., AZ, BA, ..., ZZ, then AAA, and so on. "
                "Given a column number (1 is A, 26 is Z, 27 is AA), return its name.",
        "signature": "columnName(columnNumber: integer) -> string",
        "constraints": ["1 <= columnNumber <= 2^31 - 1"],
        "examples": [
            {"input": {"columnNumber": 28}, "explanation": "After Z comes AA, so 27 is AA and 28 is AB."},
            {"input": {"columnNumber": 701}, "explanation": "Z is 26 and Y is 25, and 26 * 26 + 25 = 701."},
        ],
        "compare": "exact",
        "solve": """
            def solve(columnNumber):
                letters = []
                n = columnNumber
                while n > 0:
                    n -= 1
                    letters.append(chr(ord('A') + n % 26))
                    n //= 26
                return ''.join(reversed(letters))
        """,
        "brute": """
            def solve(columnNumber):
                name = ['A']
                for _ in range(columnNumber - 1):
                    i = len(name) - 1
                    while i >= 0 and name[i] == 'Z':
                        name[i] = 'A'
                        i -= 1
                    if i < 0:
                        name.insert(0, 'A')
                    else:
                        name[i] = chr(ord(name[i]) + 1)
                return ''.join(name)
        """,
        "random_input": """
            def random_input(rng):
                return {'columnNumber': rng.randint(1, 2000)}
        """,
        "brief": make_brief(
            "cb-excel-sheet-column-title", "Spreadsheet Column Name",
            "Can the candidate handle a base-26 system with no zero digit, which is where the off-by-one lives.",
            ["**Recognizes bijective base 26**: digits run 1 to 26, not 0 to 25.",
             "**Subtracts 1 before each modulo and division**, and explains why.",
             "**Builds the letters in reverse** and states O(log n) time."],
            "plain base-26 conversion, giving wrong answers at Z and its multiples.",
            "a correct conversion after fixing the off-by-one on a traced example.",
            "the subtract-one conversion explained cleanly, with Z, AZ and ZZ traced.",
            "Count up from A, incrementing the name like an odometer: O(n).",
            "Repeatedly take (n - 1) % 26 as the last letter and n = (n - 1) // 26. O(log n).",
            "26 (Z); 27 (AA); 52 (AZ); 702 (ZZ).",
            "a correct conversion with help on the off-by-one.",
            "the conversion unaided.",
            "all of Mid, plus the reverse conversion.",
        ),
    },
    {
        "slug": "cb-greatest-common-divisor-of-strings",
        "title": "Longest String Dividing Both",
        "text": "A string t divides a string s if s is t repeated one or more times. Given strings s1 and s2, return "
                "the longest string that divides both, or an empty string if none does.",
        "signature": "stringGcd(s1: string, s2: string) -> string",
        "constraints": ["1 <= s1.length, s2.length <= 1000", "s1 and s2 contain only lowercase English letters"],
        "examples": [
            {"input": {"s1": "xyxyxy", "s2": "xyxy"},
             "explanation": "xyxyxy is xy three times and xyxy is xy twice; no longer string divides both."},
            {"input": {"s1": "abc", "s2": "ab"}, "explanation": "No string repeats to make both abc and ab."},
        ],
        "compare": "exact",
        "solve": """
            from math import gcd

            def solve(s1, s2):
                if s1 + s2 != s2 + s1:
                    return ''
                return s1[:gcd(len(s1), len(s2))]
        """,
        "brute": """
            def solve(s1, s2):
                for length in range(min(len(s1), len(s2)), 0, -1):
                    t = s1[:length]
                    if len(s1) % length == 0 and len(s2) % length == 0 and \\
                            t * (len(s1) // length) == s1 and t * (len(s2) // length) == s2:
                        return t
                return ''
        """,
        "random_input": """
            def random_input(rng):
                unit = ''.join(rng.choice('ab') for _ in range(rng.randint(1, 3)))
                if rng.random() < 0.6:
                    return {'s1': unit * rng.randint(1, 4), 's2': unit * rng.randint(1, 4)}
                return {'s1': ''.join(rng.choice('ab') for _ in range(rng.randint(1, 6))),
                        's2': ''.join(rng.choice('ab') for _ in range(rng.randint(1, 6)))}
        """,
        "brief": make_brief(
            "cb-greatest-common-divisor-of-strings", "Longest String Dividing Both",
            "Can the candidate connect repeated strings to the gcd of their lengths, and know the s1 + s2 == "
            "s2 + s1 test.",
            ["**Tries candidate lengths** from the longest down, checking both strings, as a correct start.",
             "**Uses the gcd of the lengths**, and explains why only that length can work.",
             "**Knows the s1 + s2 == s2 + s1 check** for whether any common divisor exists.",
             "**States complexity**: O(m + n) for the gcd approach."],
            "takes the common prefix; checks only lengths, not contents.",
            "a correct candidate-length search with complexity.",
            "the gcd solution with the concatenation test explained.",
            "Try each prefix length that divides both lengths, longest first: O(min(m, n) x (m + n)).",
            "If s1 + s2 == s2 + s1, the answer is the prefix of length gcd(m, n). O(m + n).",
            "Equal strings; one string a repeat of the other; no common divisor.",
            "a correct search.",
            "the search or the gcd idea with a hint.",
            "the gcd solution with the concatenation proof.",
        ),
    },
    {
        "slug": "cb-transpose-matrix",
        "title": "Transpose a Matrix",
        "text": "Given a matrix, return its transpose: the value at row r, column c moves to row c, column r, so rows "
                "become columns.",
        "signature": "transpose(matrix: list of lists of integers) -> list of lists of integers",
        "constraints": ["1 <= rows, columns <= 1000", "1 <= rows x columns <= 10^5",
                        "-10^9 <= matrix[r][c] <= 10^9"],
        "examples": [
            {"input": {"matrix": [[1, 2, 3], [4, 5, 6]]},
             "explanation": "The first row 1, 2, 3 becomes the first column."},
            {"input": {"matrix": [[1, 2], [3, 4]]}, "explanation": "2 and 3 swap places across the diagonal."},
        ],
        "compare": "exact",
        "diagram": GRID_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(matrix):
                rows, columns = len(matrix), len(matrix[0])
                result = [[0] * rows for _ in range(columns)]
                for r in range(rows):
                    for c in range(columns):
                        result[c][r] = matrix[r][c]
                return result
        """,
        "brute": """
            def solve(matrix):
                return [list(column) for column in zip(*matrix)]
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'matrix': [[rng.randint(-9, 9) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-transpose-matrix", "Transpose a Matrix",
            "A warm-up on 2D indexing with non-square shapes.",
            ["**Allocates a columns x rows result** for non-square input.",
             "**Copies matrix[r][c] to result[c][r].**",
             "**States O(rows x columns) time and space**; knows in-place transpose only works for square "
             "matrices."],
            "assumes a square matrix; swaps in place on a rectangle.",
            "a correct solution for any shape.",
            "a correct solution plus the in-place square case.",
            "Build each result row from one input column: O(rows x columns).",
            "Allocate the transposed shape and copy. O(rows x columns).",
            "One row; one column; square matrices.",
            "a correct solution.",
            "a correct solution for rectangles.",
            "all of Mid quickly, with the in-place square variant.",
        ),
    },
    {
        "slug": "cb-non-cyclical-number",
        "title": "Digit-Square Chain",
        "text": "Starting from a positive integer n, repeatedly replace the number with the sum of the squares of its "
                "digits. Return true if this eventually reaches 1, and false if it loops forever without reaching 1.",
        "signature": "reachesOne(n: integer) -> boolean",
        "constraints": ["1 <= n <= 2^31 - 1"],
        "examples": [
            {"input": {"n": 19},
             "explanation": "1 + 81 = 82, then 64 + 4 = 68, then 36 + 64 = 100, then 1."},
            {"input": {"n": 2},
             "explanation": "The values go 4, 16, 37, 58, 89, 145, 42, 20 and back to 4, never reaching 1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n):
                def step(value):
                    return sum(int(digit) ** 2 for digit in str(value))
                slow, fast = n, step(n)
                while fast != 1 and slow != fast:
                    slow = step(slow)
                    fast = step(step(fast))
                return fast == 1
        """,
        "brute": """
            def solve(n):
                seen = set()
                while n != 1 and n not in seen:
                    seen.add(n)
                    n = sum(int(digit) ** 2 for digit in str(n))
                return n == 1
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(1, 10 ** 6)}
        """,
        "brief": make_brief(
            "cb-non-cyclical-number", "Digit-Square Chain",
            "Can the candidate recognize cycle detection in a sequence of numbers and bound why it must either "
            "reach 1 or repeat.",
            ["**Detects a repeat** with a seen set, or with Floyd's slow and fast pointers for O(1) space.",
             "**Explains why the sequence can't grow forever** (a large number's digit-square sum is much "
             "smaller), so it must hit 1 or cycle.",
             "**Extracts digits correctly.**"],
            "loops without a stopping rule; a fixed iteration cap with no reasoning.",
            "a correct seen-set solution.",
            "Floyd's version with the boundedness argument.",
            "Follow the sequence, remembering every value seen: stops on 1 or a repeat.",
            "Floyd's cycle detection on the sequence. O(log n) per step, O(1) space.",
            "n = 1; numbers that reach 1 quickly (10, 100); unhappy numbers entering the 4 cycle.",
            "a correct seen-set solution.",
            "seen set with the boundedness argument.",
            "Floyd's version and the argument.",
        ),
    },
    {
        "slug": "cb-plus-one",
        "title": "Add One to a Digit List",
        "text": "A non-negative integer is given as a list of its digits, most significant first, with no leading "
                "zeros (except for the number 0 itself). Return the digits of the number plus one, in the same form.",
        "signature": "plusOne(digits: list of integers) -> list of integers",
        "constraints": ["1 <= digits.length <= 100", "0 <= digits[i] <= 9", "No leading zeros unless the number is 0"],
        "examples": [
            {"input": {"digits": [1, 2, 9]}, "explanation": "129 + 1 = 130: the 9 becomes 0 and carries into the 2."},
            {"input": {"digits": [9, 9]}, "explanation": "99 + 1 = 100, which needs one more digit."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(digits):
                return '' if digits[0] != 0 or len(digits) == 1 else 'leading zero'
        """,
        "solve": """
            def solve(digits):
                result = list(digits)
                for i in range(len(result) - 1, -1, -1):
                    if result[i] < 9:
                        result[i] += 1
                        return result
                    result[i] = 0
                return [1] + result
        """,
        "brute": """
            def solve(digits):
                return [int(d) for d in str(int(''.join(map(str, digits))) + 1)]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 5)
                digits = [rng.choice((9, 9, rng.randint(0, 9))) for _ in range(n)]
                if n > 1 and digits[0] == 0:
                    digits[0] = rng.randint(1, 9)
                return {'digits': digits}
        """,
        "brief": make_brief(
            "cb-plus-one", "Add One to a Digit List",
            "Can the candidate handle carrying from the last digit, including the all-nines case, without "
            "converting to a (possibly overflowing) integer.",
            ["**Walks from the last digit**, setting 9s to 0 and stopping at the first digit below 9.",
             "**Prepends a 1** when every digit was 9.",
             "**Avoids converting to an integer**, since 100 digits overflow fixed-width types.",
             "**States O(n) time.**"],
            "converts to an integer (overflows in most languages); mishandles all nines.",
            "a correct carry loop.",
            "the carry loop with the early return and the all-nines case explained.",
            "Convert to a big integer, add one, convert back.",
            "Carry from the end, returning early. O(n) time, O(1) extra space except the all-nines case.",
            "[9]; all nines; [0]; a 9 in the middle.",
            "a correct loop.",
            "the loop with edge cases.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-remove-element",
        "title": "Remove a Value in Place",
        "text": "Given a list nums and a value val, remove every occurrence of val from nums in place: move the values "
                "you keep to the front, in their original order, using O(1) extra memory. Return k, the number of "
                "values kept; the first k values of nums are what is checked.",
        "signature": "removeValue(nums: list of integers, val: integer) -> integer k (nums is changed in place)",
        "constraints": ["0 <= nums.length <= 100", "0 <= nums[i] <= 50", "0 <= val <= 100",
                        "The examples write the result as [k, the first k values of nums after the call]"],
        "examples": [
            {"input": {"nums": [3, 2, 2, 3], "val": 3}, "explanation": "The two 3s go, leaving 2 and 2."},
            {"input": {"nums": [0, 1, 2, 2, 3, 0, 4, 2], "val": 2},
             "explanation": "Removing the three 2s keeps five values, 0, 1, 3, 0, 4, in their original order."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, val):
                write = 0
                for value in nums:
                    if value != val:
                        nums[write] = value
                        write += 1
                return [write, nums[:write]]
        """,
        "brute": """
            def solve(nums, val):
                kept = [value for value in nums if value != val]
                return [len(kept), kept]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 4) for _ in range(rng.randint(0, 8))], 'val': rng.randint(0, 4)}
        """,
        "brief": make_brief(
            "cb-remove-element", "Remove a Value in Place",
            "Can the candidate compact an array in place with a read pointer and a write pointer.",
            ["**Uses a write index** that advances only for kept values.",
             "**Keeps the order** of the remaining values.",
             "**States O(n) time and O(1) extra space**; may mention the swap-with-end variant when order "
             "doesn't matter."],
            "builds a new list despite the in-place requirement; shifts the whole array on every removal (O(n^2)).",
            "a correct two-pointer compaction.",
            "the compaction plus the order-free swap variant and when it saves writes.",
            "Build a new list of kept values: O(n) time, O(n) space.",
            "Read and write pointers in one pass. O(n) time, O(1) extra space.",
            "Empty list; every value removed; nothing removed.",
            "a correct compaction.",
            "the two-pointer compaction unaided.",
            "all of Mid plus the variant that minimizes writes.",
        ),
    },
    {
        "slug": "cb-reverse-string",
        "title": "Reverse Characters in Place",
        "text": "Given a list of characters, reverse it in place using O(1) extra memory, and return the list.",
        "signature": "reverseCharacters(characters: list of characters) -> list of characters",
        "constraints": ["1 <= characters.length <= 10^5", "Each character is a printable ASCII character"],
        "examples": [
            {"input": {"characters": ["c", "o", "d", "e"]}, "explanation": "The last character, e, comes first."},
            {"input": {"characters": ["a", "b"]}, "explanation": "The two characters swap."},
        ],
        "compare": "exact",
        "solve": """
            def solve(characters):
                left, right = 0, len(characters) - 1
                while left < right:
                    characters[left], characters[right] = characters[right], characters[left]
                    left += 1
                    right -= 1
                return characters
        """,
        "brute": """
            def solve(characters):
                return list(reversed(characters))
        """,
        "random_input": """
            def random_input(rng):
                return {'characters': [rng.choice('abc!') for _ in range(rng.randint(1, 7))]}
        """,
        "brief": make_brief(
            "cb-reverse-string", "Reverse Characters in Place",
            "A warm-up on two pointers swapping toward the middle.",
            ["**Swaps the ends and moves inward** until the pointers meet.",
             "**Handles odd and even lengths.**",
             "**States O(n) time and O(1) space.**"],
            "builds a new reversed list despite the in-place requirement.",
            "a correct two-pointer swap.",
            "a correct swap with the stopping condition explained.",
            "Copy in reverse order: O(n) space.",
            "Two pointers swapping toward the middle. O(n) time, O(1) space.",
            "One character; even and odd lengths.",
            "a correct swap.",
            "a correct swap quickly.",
            "trivially correct.",
        ),
    },
    {
        "slug": "cb-merge-sorted-array",
        "title": "Merge Into the First List",
        "text": "nums1 has length m + n: its first m values are sorted in non-decreasing order, followed by n zeros as "
                "empty slots. nums2 holds n values, also sorted. Merge nums2 into nums1 in place so that nums1 holds "
                "all m + n values in sorted order, and return nums1.",
        "signature": "mergeInto(nums1: list of integers, m: integer, nums2: list of integers, n: integer) -> list of "
                     "integers",
        "constraints": ["nums1.length == m + n and nums2.length == n", "0 <= m, n <= 200",
                        "-10^9 <= values <= 10^9", "The first m values of nums1 and all of nums2 are sorted"],
        "examples": [
            {"input": {"nums1": [4, 5, 0, 0], "m": 2, "nums2": [1, 6], "n": 2},
             "explanation": "1 goes before 4 and 5, and 6 after them."},
            {"input": {"nums1": [0], "m": 0, "nums2": [7], "n": 1},
             "explanation": "nums1 holds no values yet, so the result is just 7."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums1, m, nums2, n):
                if len(nums1) != m + n or len(nums2) != n:
                    return 'lengths do not match m and n'
                if any(value != 0 for value in nums1[m:]):
                    return 'the empty slots are not zeros'
                if nums1[:m] != sorted(nums1[:m]) or nums2 != sorted(nums2):
                    return 'input not sorted'
                return ''
        """,
        "solve": """
            def solve(nums1, m, nums2, n):
                i, j, write = m - 1, n - 1, m + n - 1
                while j >= 0:
                    if i >= 0 and nums1[i] > nums2[j]:
                        nums1[write] = nums1[i]
                        i -= 1
                    else:
                        nums1[write] = nums2[j]
                        j -= 1
                    write -= 1
                return nums1
        """,
        "brute": """
            def solve(nums1, m, nums2, n):
                return sorted(nums1[:m] + nums2)
        """,
        "random_input": """
            def random_input(rng):
                m, n = rng.randint(0, 4), rng.randint(0, 4)
                first = sorted(rng.randint(-5, 5) for _ in range(m))
                return {'nums1': first + [0] * n, 'm': m, 'nums2': sorted(rng.randint(-5, 5) for _ in range(n)),
                        'n': n}
        """,
        "brief": make_brief(
            "cb-merge-sorted-array", "Merge Into the First List",
            "Can the candidate see that merging from the back avoids overwriting values it still needs.",
            ["**Fills nums1 from the end**, taking the larger of the two current tails.",
             "**Explains why going forward would overwrite** unmerged values.",
             "**Stops when nums2 is used up** (the rest of nums1 is already in place).",
             "**States O(m + n) time and O(1) extra space.**"],
            "merges forward and overwrites values; copies and sorts without noting the in-place requirement.",
            "a correct back-to-front merge.",
            "the back-to-front merge with the stopping rule and overwrite argument.",
            "Copy the m values out, merge forward into nums1: O(m + n) time, O(m) space; or sort: O((m + n) log).",
            "Three pointers from the back. O(m + n) time, O(1) extra space.",
            "m = 0; n = 0; all of nums2 smaller than nums1; duplicates.",
            "a correct merge, possibly with extra space.",
            "the in-place back-to-front merge.",
            "all of Mid quickly with the reasoning.",
        ),
    },
    {
        "slug": "cb-remove-duplicates-from-sorted-array",
        "title": "Remove Repeats From a Sorted List",
        "text": "Given a list nums sorted in non-decreasing order, remove the repeated values in place so each value "
                "appears once: move the distinct values to the front, in order, using O(1) extra memory. Return k, "
                "the number of distinct values; the first k values of nums are what is checked.",
        "signature": "removeRepeats(nums: list of integers) -> integer k (nums is changed in place)",
        "constraints": ["1 <= nums.length <= 3 * 10^4", "-100 <= nums[i] <= 100",
                        "nums is sorted in non-decreasing order",
                        "The examples write the result as [k, the first k values of nums after the call]"],
        "examples": [
            {"input": {"nums": [1, 1, 2]}, "explanation": "The distinct values are 1 and 2."},
            {"input": {"nums": [-1, 0, 0, 0, 3, 3]}, "explanation": "The distinct values are -1, 0 and 3."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums):
                return '' if nums == sorted(nums) else 'nums is not sorted'
        """,
        "solve": """
            def solve(nums):
                write = 1
                for i in range(1, len(nums)):
                    if nums[i] != nums[write - 1]:
                        nums[write] = nums[i]
                        write += 1
                return [write, nums[:write]]
        """,
        "brute": """
            def solve(nums):
                distinct = sorted(set(nums))
                return [len(distinct), distinct]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': sorted(rng.randint(-3, 3) for _ in range(rng.randint(1, 8)))}
        """,
        "brief": make_brief(
            "cb-remove-duplicates-from-sorted-array", "Remove Repeats From a Sorted List",
            "Can the candidate use the sorted order to compact distinct values with two pointers.",
            ["**Keeps a write index** and copies a value only when it differs from the last written one.",
             "**Uses sortedness** (equal values are adjacent), so no set is needed.",
             "**States O(n) time and O(1) extra space.**"],
            "uses a set and loses the in-place requirement; compares with the wrong neighbor.",
            "a correct two-pointer compaction.",
            "the compaction, the sortedness argument, and the 'at most twice' variant.",
            "Collect distinct values with a set: O(n) space.",
            "Read and write pointers comparing with the last written value. O(n) time, O(1) space.",
            "All equal; all distinct; a single element.",
            "a correct compaction.",
            "the compaction unaided.",
            "all of Mid plus the generalization to keeping at most k copies.",
        ),
    },
]
