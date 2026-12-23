"""Batch 12: ten Medium problems (strings, binary search, linked lists, a BST). See write_batch.py for the shape."""
import textwrap

from authoring.batches.briefs import make_brief


def joined(*parts):
    """Code pieces written at different indents, as one dedented source."""
    return "\n\n".join(textwrap.dedent(part).strip() for part in parts)


LIST_FORMAT = "The examples write a linked list as its values from head to tail"
TREE_FORMAT = "The examples write a tree in level order, with null for a missing child"

PROBLEMS = [
    {
        "slug": "cb-simplify-path",
        "title": "Simplify a File Path",
        "text": "Given an absolute Unix-style path, return its simplest form. In the path, \"/\" separates names and "
                "several slashes in a row count as one. \".\" means the current directory and is dropped. \"..\" "
                "means the parent directory and removes the name before it (at the root it does nothing). Any other "
                "name, including \"...\", is an ordinary directory name. The result starts with a single \"/\", "
                "separates names with single slashes, and has no trailing slash (the root is just \"/\").",
        "signature": "simplifyPath(path: string) -> string",
        "constraints": ["1 <= path.length <= 3000", "path starts with \"/\"",
                        "path contains English letters, digits, \".\", \"/\" and \"_\""],
        "examples": [
            {"input": {"path": "/home//user/./docs/../"},
             "explanation": "The double slash counts as one, the single dot is dropped, and the two dots remove docs."},
            {"input": {"path": "/../a/.../b"},
             "explanation": "Two dots at the root do nothing, and three dots are an ordinary name."},
        ],
        "compare": "exact",
        "solve": """
            def solve(path):
                names = []
                for part in path.split('/'):
                    if part == '..':
                        if names:
                            names.pop()
                    elif part and part != '.':
                        names.append(part)
                return '/' + '/'.join(names)
        """,
        "brute": """
            def solve(path):
                # read names character by character
                names, current = [], ''
                for character in path + '/':
                    if character != '/':
                        current += character
                        continue
                    if current == '..':
                        names = names[:-1]
                    elif current not in ('', '.'):
                        names = names + [current]
                    current = ''
                return '/' + '/'.join(names)
        """,
        "random_input": """
            def random_input(rng):
                parts = [rng.choice(['a', 'b', '.', '..', '...', '', 'c_1']) for _ in range(rng.randint(0, 6))]
                return {'path': '/' + '/'.join(parts) + rng.choice(['', '/'])}
        """,
        "brief": make_brief(
            "cb-simplify-path", "Simplify a File Path",
            "Can the candidate tokenize a path and use a stack of directory names, handling every special case.",
            ["**Splits on '/'** and ignores empty parts and '.'.",
             "**Pops for '..'** only when the stack isn't empty.",
             "**Treats other names, including '...', as directories.**",
             "**Joins with '/' and handles the root**; states O(n) time."],
            "string replacement hacks that break on '...'; '..' at the root crashing or going 'above' it.",
            "a correct stack solution.",
            "the stack solution with every edge case traced.",
            "Process the path character by character, building names.",
            "Split, then a stack of names. O(n) time and space.",
            "The root alone; trailing slash; '..' at the root; '...'; repeated slashes.",
            "a correct stack solution.",
            "the stack solution with all cases.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-decode-string",
        "title": "Decode Repeated Groups",
        "text": "An encoded string uses the rule k[text], meaning text repeated k times; groups can be nested. Given a "
                "valid encoded string, return the decoded string. Digits only appear as repeat counts, and k is a "
                "positive integer.",
        "signature": "decode(s: string) -> string",
        "constraints": ["1 <= s.length <= 30", "s contains lowercase English letters, digits and square brackets",
                        "s is valid, and the decoded length is at most 10^5"],
        "examples": [
            {"input": {"s": "2[ab3[c]]d"},
             "explanation": "3[c] is ccc, so ab3[c] is abccc, repeated twice, then d."},
            {"input": {"s": "x2[y]"}, "explanation": "x, then y twice."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                stack = []
                current, count = '', 0
                for character in s:
                    if character.isdigit():
                        count = count * 10 + int(character)
                    elif character == '[':
                        stack.append((current, count))
                        current, count = '', 0
                    elif character == ']':
                        before, repeat = stack.pop()
                        current = before + current * repeat
                    else:
                        current += character
                return current
        """,
        "brute": """
            import re

            def solve(s):
                while '[' in s:
                    s = re.sub(r'(\\d+)\\[([a-z]*)\\]', lambda m: m.group(2) * int(m.group(1)), s)
                return s
        """,
        "random_input": """
            def random_input(rng):
                def build(depth):
                    out = ''
                    for _ in range(rng.randint(1, 2)):
                        if depth > 0 and rng.random() < 0.5:
                            out += str(rng.randint(1, 3)) + '[' + build(depth - 1) + ']'
                        else:
                            out += ''.join(rng.choice('ab') for _ in range(rng.randint(1, 2)))
                    return out
                return {'s': build(2)}
        """,
        "brief": make_brief(
            "cb-decode-string", "Decode Repeated Groups",
            "Can the candidate handle nesting with a stack (or recursion), including multi-digit counts.",
            ["**Pushes the string so far and the count** on '[' and combines on ']'.",
             "**Parses multi-digit counts** (k can be 10 or more).",
             "**Or uses recursion** that returns the decoded text and the position after ']'.",
             "**States complexity** in terms of the output length."],
            "single-digit counts only; fails on nesting.",
            "a correct stack or recursive solution.",
            "a clean solution with multi-digit counts and the output-size complexity.",
            "Repeatedly expand the innermost group with pattern matching.",
            "One pass with a stack of (previous text, count). O(output length).",
            "Nested groups; counts above 9; letters after a group; no groups at all.",
            "a correct solution with help on nesting.",
            "the stack or recursive solution unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-search-2d-matrix",
        "title": "Search a Sorted Matrix",
        "text": "matrix has rows sorted in increasing order, and the first value of each row is greater than the last "
                "value of the row before it. Given a target, return true if it is in the matrix, and false otherwise. "
                "Your solution must run in O(log(rows x columns)) time.",
        "signature": "searchMatrix(matrix: list of lists of integers, target: integer) -> boolean",
        "constraints": ["1 <= rows, columns <= 100", "-10^4 <= matrix[r][c], target <= 10^4"],
        "examples": [
            {"input": {"matrix": [[1, 3, 5], [7, 9, 11], [13, 15, 17]], "target": 9},
             "explanation": "9 is in the middle row."},
            {"input": {"matrix": [[1, 3, 5], [7, 9, 11], [13, 15, 17]], "target": 4},
             "explanation": "4 would fall between 3 and 5, but it isn't there."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(matrix, target):
                flat = [value for row in matrix for value in row]
                return '' if all(a < b for a, b in zip(flat, flat[1:])) else 'matrix is not sorted as described'
        """,
        "diagram": """
            def diagram(matrix, target):
                return draw_grid(matrix)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(matrix, target):
                columns = len(matrix[0])
                low, high = 0, len(matrix) * columns - 1
                while low <= high:
                    middle = (low + high) // 2
                    value = matrix[middle // columns][middle % columns]
                    if value == target:
                        return True
                    if value < target:
                        low = middle + 1
                    else:
                        high = middle - 1
                return False
        """,
        "brute": """
            def solve(matrix, target):
                return any(target in row for row in matrix)
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                values = sorted(rng.sample(range(-30, 30), rows * columns))
                return {'matrix': [values[r * columns:(r + 1) * columns] for r in range(rows)],
                        'target': rng.randint(-31, 31)}
        """,
        "brief": make_brief(
            "cb-search-2d-matrix", "Search a Sorted Matrix",
            "Can the candidate treat the matrix as one sorted list and binary search it with index arithmetic.",
            ["**Maps a flat index to (index // columns, index % columns).**",
             "**Binary searches the whole range** in O(log(rows x columns)).",
             "**Or searches rows, then within the row**, with the same complexity.",
             "**Contrasts with the staircase search** for matrices sorted only by rows and columns."],
            "scans everything; searches each row separately (O(rows log columns)) and calls it optimal.",
            "a correct two-step or flat binary search.",
            "the flat binary search with clean index math and the staircase contrast.",
            "Scan every value: O(rows x columns).",
            "Binary search over the flattened index range. O(log(rows x columns)).",
            "One row; one column; target smaller than all or larger than all.",
            "a correct binary search, maybe two-step.",
            "the flat binary search unaided.",
            "all of Mid plus the staircase variant.",
        ),
    },
    {
        "slug": "cb-capacity-to-ship-packages-within-d-days",
        "title": "Smallest Ship Capacity",
        "text": "weights[i] is the weight of package i. A ship carries packages in the given order: each day it loads "
                "the next packages in line, stopping before the total would exceed its capacity. Packages can't be "
                "split or reordered. Return the smallest capacity that ships every package within days days.",
        "signature": "shipCapacity(weights: list of integers, days: integer) -> integer",
        "constraints": ["1 <= days <= weights.length <= 5 * 10^4", "1 <= weights[i] <= 500"],
        "examples": [
            {"input": {"weights": [4, 1, 3, 2, 5], "days": 3},
             "explanation": "With capacity 5 the days carry 4 + 1, 3 + 2 and 5; the package of 5 rules out anything "
                            "smaller."},
            {"input": {"weights": [1, 2, 3, 1, 1], "days": 4},
             "explanation": "The 3 can't be split, and capacity 3 ships everything in three days: 1 + 2, 3, 1 + 1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(weights, days):
                def days_needed(capacity):
                    count, load = 1, 0
                    for weight in weights:
                        if load + weight > capacity:
                            count += 1
                            load = 0
                        load += weight
                    return count
                low, high = max(weights), sum(weights)
                while low < high:
                    middle = (low + high) // 2
                    if days_needed(middle) <= days:
                        high = middle
                    else:
                        low = middle + 1
                return low
        """,
        "brute": """
            def solve(weights, days):
                capacity = max(weights)
                while True:
                    count, load = 1, 0
                    for weight in weights:
                        if load + weight > capacity:
                            count, load = count + 1, 0
                        load += weight
                    if count <= days:
                        return capacity
                    capacity += 1
        """,
        "random_input": """
            def random_input(rng):
                weights = [rng.randint(1, 9) for _ in range(rng.randint(1, 8))]
                return {'weights': weights, 'days': rng.randint(1, len(weights))}
        """,
        "brief": make_brief(
            "cb-capacity-to-ship-packages-within-d-days", "Smallest Ship Capacity",
            "Can the candidate binary search the answer with a greedy day-count check, choosing the right bounds.",
            ["**Greedy check**: fill each day in order until the next package would overflow, count days.",
             "**Monotonic**: more capacity never needs more days, so binary search applies.",
             "**Bounds**: max(weights) (a package can't be split) to sum(weights) (one day).",
             "**States O(n log(sum))** time."],
            "starts the search at 1 (capacities below the heaviest package are impossible); reorders packages.",
            "a correct binary search on the answer.",
            "the search with the bounds and monotonicity justified.",
            "Try every capacity from max(weights) up: O(n x sum).",
            "Binary search the capacity in [max, sum] with a greedy day count. O(n log(sum)).",
            "days = 1 (the total); days = number of packages (the heaviest); one heavy package.",
            "binary search on the answer with a hint.",
            "the search with correct bounds.",
            "all of Mid quickly, naming the pattern.",
        ),
    },
    {
        "slug": "cb-find-minimum-in-rotated-sorted-array",
        "title": "Smallest Value in a Rotated List",
        "text": "nums was sorted in increasing order with no duplicates, then rotated: some number of elements from "
                "its start (possibly none) were moved, in order, to its end. Return the smallest value. Your solution "
                "must run in O(log n) time.",
        "signature": "findMin(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 5000", "-5000 <= nums[i] <= 5000", "All values are different"],
        "examples": [
            {"input": {"nums": [3, 4, 5, 1, 2]}, "explanation": "The list was 1, 2, 3, 4, 5 rotated by three."},
            {"input": {"nums": [11, 13, 15, 17]}, "explanation": "It wasn't rotated, so the first value is smallest."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums):
                drops = sum(1 for a, b in zip(nums, nums[1:]) if a > b)
                if len(set(nums)) != len(nums) or drops > 1 or (drops == 1 and nums[-1] > nums[0]):
                    return 'not a rotated sorted list of distinct values'
                return ''
        """,
        "solve": """
            def solve(nums):
                low, high = 0, len(nums) - 1
                while low < high:
                    middle = (low + high) // 2
                    if nums[middle] > nums[high]:
                        low = middle + 1
                    else:
                        high = middle
                return nums[low]
        """,
        "brute": """
            def solve(nums):
                return min(nums)
        """,
        "random_input": """
            def random_input(rng):
                values = sorted(rng.sample(range(-20, 20), rng.randint(1, 8)))
                shift = rng.randrange(len(values))
                return {'nums': values[shift:] + values[:shift]}
        """,
        "brief": make_brief(
            "cb-find-minimum-in-rotated-sorted-array", "Smallest Value in a Rotated List",
            "Can the candidate binary search for the rotation point by comparing the middle with the right end.",
            ["**Compares nums[middle] with nums[high]**: if larger, the minimum is to the right.",
             "**Keeps the middle in range** when it could be the minimum (high = middle).",
             "**Handles the unrotated case** and one or two elements.",
             "**States O(log n).**"],
            "a linear scan; comparing with the left end and mishandling the unrotated case.",
            "a correct binary search.",
            "the search with its invariant explained, and why duplicates would break it.",
            "Take the minimum by scanning: O(n).",
            "Binary search comparing the middle with the right end. O(log n).",
            "No rotation; rotation by one; two elements.",
            "a correct binary search with help.",
            "the search unaided.",
            "all of Mid plus the duplicates variant.",
        ),
    },
    {
        "slug": "cb-search-in-rotated-sorted-array-ii",
        "title": "Search a Rotated List With Repeats",
        "text": "nums was sorted in non-decreasing order (values may repeat), then rotated: some number of elements "
                "from its start (possibly none) were moved, in order, to its end. Given a target, return true if it is "
                "in nums, and false otherwise, searching as efficiently as you can.",
        "signature": "searchRotatedRepeats(nums: list of integers, target: integer) -> boolean",
        "constraints": ["1 <= nums.length <= 5000", "-10^4 <= nums[i], target <= 10^4",
                        "nums is a rotation of a list sorted in non-decreasing order"],
        "examples": [
            {"input": {"nums": [4, 4, 5, 1, 2, 4], "target": 2}, "explanation": "2 is in the list, after the 1."},
            {"input": {"nums": [1, 1, 3, 1], "target": 2}, "explanation": "The list holds only 1s and a 3."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums, target):
                for shift in range(len(nums)):
                    candidate = nums[shift:] + nums[:shift]
                    if candidate == sorted(candidate):
                        return ''
                return 'not a rotation of a sorted list'
        """,
        "solve": """
            def solve(nums, target):
                low, high = 0, len(nums) - 1
                while low <= high:
                    middle = (low + high) // 2
                    if nums[middle] == target:
                        return True
                    if nums[low] == nums[middle] == nums[high]:
                        low += 1
                        high -= 1
                    elif nums[low] <= nums[middle]:
                        if nums[low] <= target < nums[middle]:
                            high = middle - 1
                        else:
                            low = middle + 1
                    else:
                        if nums[middle] < target <= nums[high]:
                            low = middle + 1
                        else:
                            high = middle - 1
                return False
        """,
        "brute": """
            def solve(nums, target):
                return target in nums
        """,
        "random_input": """
            def random_input(rng):
                values = sorted(rng.randint(0, 4) for _ in range(rng.randint(1, 8)))
                shift = rng.randrange(len(values))
                return {'nums': values[shift:] + values[:shift], 'target': rng.randint(-1, 5)}
        """,
        "brief": make_brief(
            "cb-search-in-rotated-sorted-array-ii", "Search a Rotated List With Repeats",
            "Can the candidate extend the rotated binary search to duplicates, and explain why the worst case "
            "becomes O(n).",
            ["**Uses the sorted-half rule** from the distinct case.",
             "**Shrinks both ends** when nums[low], nums[middle] and nums[high] are equal and the sorted half "
             "can't be told.",
             "**Explains the O(n) worst case** (for example all equal values but one).",
             "**Average O(log n).**"],
            "applies the distinct-value search unchanged and misses cases like [1, 1, 3, 1].",
            "a correct search with the equal-ends shrink.",
            "the search with a clear explanation of why O(log n) is impossible in the worst case.",
            "Scan for the target: O(n).",
            "Rotated binary search, shrinking both ends when they equal the middle. O(log n) average, O(n) worst.",
            "All equal values; duplicates around the pivot; target at the pivot.",
            "a linear scan with understanding, or the search with help.",
            "the search with the equal-ends case.",
            "all of Mid with the worst-case argument.",
        ),
    },
    {
        "slug": "cb-add-two-numbers",
        "title": "Add Two Numbers Stored as Lists",
        "text": "Two non-negative integers are stored as linked lists with their digits in reverse order (the head is "
                "the ones digit). Given the two heads, return the head of a linked list holding their sum, also in "
                "reverse order. Neither number has leading zeros, except the number 0 itself.",
        "signature": "addNumbers(l1: head node of a linked list, l2: head node of a linked list) -> head node of the "
                     "sum's list",
        "constraints": [LIST_FORMAT, "Each list has between 1 and 100 nodes", "Each node value is a digit from 0 to 9",
                        "No leading zeros except for the number 0"],
        "examples": [
            {"input": {"l1": [9, 9], "l2": [1]}, "explanation": "99 + 1 = 100, written in reverse as 0, 0, 1."},
            {"input": {"l1": [3, 4], "l2": [5]}, "explanation": "43 + 5 = 48, written in reverse as 8, 4."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(l1, l2):
                for digits in (l1, l2):
                    if len(digits) > 1 and digits[-1] == 0:
                        return 'leading zero'
                return ''
        """,
        "solve": """
            def solve(l1, l2):
                result, carry, i = [], 0, 0
                while i < len(l1) or i < len(l2) or carry:
                    total = carry + (l1[i] if i < len(l1) else 0) + (l2[i] if i < len(l2) else 0)
                    result.append(total % 10)
                    carry = total // 10
                    i += 1
                return result
        """,
        "brute": """
            def solve(l1, l2):
                total = int(''.join(map(str, reversed(l1)))) + int(''.join(map(str, reversed(l2))))
                return [int(d) for d in reversed(str(total))]
        """,
        "random_input": """
            def random_input(rng):
                def number():
                    digits = [rng.choice((9, rng.randint(0, 9))) for _ in range(rng.randint(1, 5))]
                    if len(digits) > 1 and digits[-1] == 0:
                        digits[-1] = rng.randint(1, 9)
                    return digits
                return {'l1': number(), 'l2': number()}
        """,
        "brief": make_brief(
            "cb-add-two-numbers", "Add Two Numbers Stored as Lists",
            "Can the candidate do grade-school addition over linked lists, with a carry and lists of different "
            "lengths.",
            ["**Walks both lists together**, treating a finished list as 0s.",
             "**Carries correctly** and adds a final node for a leftover carry.",
             "**Uses a dummy head** to build the result.",
             "**Avoids converting to integers** (100 digits overflow fixed-width types). O(max(m, n))."],
            "converts to integers (overflows); drops the final carry.",
            "a correct digit-by-digit addition.",
            "the addition with a dummy head, the final carry, and the forward-order variant discussed.",
            "Convert to big integers, add, convert back.",
            "Digit-by-digit addition with a carry. O(max(m, n)) time.",
            "Different lengths; a final carry (99 + 1); both numbers 0.",
            "a correct addition.",
            "the addition with all edge cases.",
            "all of Mid plus the most-significant-first variant (stacks or reversal).",
        ),
    },
    {
        "slug": "cb-find-duplicate-integer",
        "title": "Find the Repeated Number",
        "text": "nums has n + 1 integers, each between 1 and n, and exactly one value appears more than once (possibly "
                "several times). Return that value without changing nums and using only O(1) extra memory.",
        "signature": "findRepeated(nums: list of integers) -> integer",
        "constraints": ["1 <= n <= 10^5", "nums.length == n + 1", "1 <= nums[i] <= n",
                        "Exactly one value appears more than once"],
        "examples": [
            {"input": {"nums": [2, 5, 1, 4, 2, 3]}, "explanation": "2 appears twice among the values 1 to 5."},
            {"input": {"nums": [1, 1, 2]}, "explanation": "1 is the value that repeats."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums):
                n = len(nums) - 1
                repeated = [v for v in set(nums) if nums.count(v) > 1]
                if n < 1 or any(not 1 <= v <= n for v in nums) or len(repeated) != 1:
                    return 'not n + 1 values in 1..n with exactly one repeated value'
                return ''
        """,
        "solve": """
            def solve(nums):
                slow = fast = nums[0]
                while True:
                    slow = nums[slow]
                    fast = nums[nums[fast]]
                    if slow == fast:
                        break
                slow = nums[0]
                while slow != fast:
                    slow = nums[slow]
                    fast = nums[fast]
                return slow
        """,
        "brute": """
            def solve(nums):
                for value in nums:
                    if nums.count(value) > 1:
                        return value
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 7)
                repeated = rng.randint(1, n)
                others = [v for v in range(1, n + 1) if v != repeated]
                rng.shuffle(others)
                copies = rng.randint(2, n + 1)
                kept = others[:n + 1 - copies]
                nums = kept + [repeated] * copies
                rng.shuffle(nums)
                return {'nums': nums}
        """,
        "brief": make_brief(
            "cb-find-duplicate-integer", "Find the Repeated Number",
            "Can the candidate meet the constraints (no changes, O(1) memory) with Floyd's cycle detection on the "
            "index-to-value map, or binary search on counts.",
            ["**Rules out the easy answers** (sorting changes the list; a set uses O(n) memory).",
             "**Binary searches the value range**, counting values <= middle (O(n log n), O(1) space).",
             "**Or models i -> nums[i] as a linked list** and uses Floyd's algorithm to find the cycle entrance, "
             "which is the duplicate (O(n)).",
             "**Explains why a cycle exists** and why its entrance is the repeated value."],
            "sorts or uses a set despite the constraints, without acknowledging them.",
            "the counting binary search, correct, with complexity.",
            "Floyd's solution with a clear explanation of the cycle and its entrance.",
            "Count each value by scanning: O(n^2), O(1) space.",
            "Floyd's cycle detection on i -> nums[i]. O(n) time, O(1) space.",
            "The value repeated many times; n = 1; the repeat at the ends.",
            "a set or sort solution, then the binary search with help.",
            "the counting binary search, or Floyd's with hints.",
            "Floyd's unaided with the proof.",
        ),
    },
    {
        "slug": "cb-reverse-linked-list-ii",
        "title": "Reverse Part of a Linked List",
        "text": "Given the head of a singly linked list and positions left <= right (counting from 1), reverse the "
                "nodes from position left to position right, leave the rest in place, and return the head.",
        "signature": "reverseBetween(head: head node of a singly linked list, left: integer, right: integer) -> head "
                     "node of the list",
        "constraints": [LIST_FORMAT, "The list has between 1 and 500 nodes", "-500 <= node value <= 500",
                        "1 <= left <= right <= the number of nodes"],
        "examples": [
            {"input": {"head": [6, 7, 8, 9], "left": 1, "right": 3},
             "explanation": "The first three nodes reverse to 8, 7, 6, and 9 stays last."},
            {"input": {"head": [5], "left": 1, "right": 1}, "explanation": "Reversing one node changes nothing."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(head, left, right):
                return '' if 1 <= left <= right <= len(head) else 'positions out of range'
        """,
        "solve": """
            def solve(head, left, right):
                # nodes as [value, next] with a dummy in front
                dummy = [None, None]
                tail = dummy
                for value in head:
                    tail[1] = [value, None]
                    tail = tail[1]
                before = dummy
                for _ in range(left - 1):
                    before = before[1]
                current = before[1]
                for _ in range(right - left):
                    moved = current[1]
                    current[1] = moved[1]
                    moved[1] = before[1]
                    before[1] = moved
                values, node = [], dummy[1]
                while node is not None:
                    values.append(node[0])
                    node = node[1]
                return values
        """,
        "brute": """
            def solve(head, left, right):
                return head[:left - 1] + head[left - 1:right][::-1] + head[right:]
        """,
        "random_input": """
            def random_input(rng):
                head = [rng.randint(-9, 9) for _ in range(rng.randint(1, 7))]
                left = rng.randint(1, len(head))
                return {'head': head, 'left': left, 'right': rng.randint(left, len(head))}
        """,
        "brief": make_brief(
            "cb-reverse-linked-list-ii", "Reverse Part of a Linked List",
            "Can the candidate reverse a sublist in one pass and reconnect both ends, including when the reversal "
            "starts at the head.",
            ["**Uses a dummy head** so left = 1 needs no special case.",
             "**Walks to the node before the range**, then reverses by moving nodes to the front of the range "
             "(or reverses and reconnects).",
             "**Reconnects both ends** correctly.",
             "**States O(n) time and O(1) space.**"],
            "copies values into an array; loses the tail after the range; mishandles left = 1.",
            "a correct reversal and reconnection.",
            "the one-pass head-insertion reversal with a dummy, traced on a small example.",
            "Copy the values out, reverse the slice, write them back: O(n) extra space.",
            "One pass with a dummy node, moving each node in the range to the front of the range. O(n) time, O(1) "
            "space.",
            "left = right; left = 1; right = the last node; a one-node list.",
            "a correct but slower solution, or the reversal with help.",
            "the in-place reversal with the dummy node.",
            "all of Mid quickly, plus reversing in groups of k.",
        ),
    },
    {
        "slug": "cb-lowest-common-ancestor-in-binary-search-tree",
        "title": "Lowest Common Ancestor in a Search Tree",
        "text": "Given the root of a binary search tree (every node's left subtree holds smaller values and its right "
                "subtree larger ones) and two values p and q that are both in the tree, return the value of their "
                "lowest common ancestor: the deepest node that has both p and q in its subtree, where a node counts "
                "as being in its own subtree.",
        "signature": "lowestCommonAncestor(root: root node of a binary search tree, p: integer, q: integer) -> integer",
        "constraints": [TREE_FORMAT, "The tree has between 2 and 10^5 nodes", "All values are different",
                        "p != q, and both are in the tree"],
        "examples": [
            {"input": {"root": [5, 3, 8, 1, 4, 7, 9], "p": 1, "q": 4},
             "explanation": "1 and 4 are both under 3, on opposite sides."},
            {"input": {"root": [5, 3, 8, 1, 4, 7, 9], "p": 7, "q": 8},
             "explanation": "7 is under 8, and 8 counts as being in its own subtree."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(root, p, q):
                values = [v for v in root if v is not None]
                return '' if p != q and p in values and q in values else 'p and q must be two values in the tree'
        """,
        "diagram": """
            def diagram(root, p, q):
                return draw_tree(root)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(root, p, q):
                # walk the level-order list as a tree of positions
                children = {}
                present, slot, k = [0], 1, 0
                while k < len(present) and slot < len(root):
                    for side in (0, 1):
                        if slot < len(root) and root[slot] is not None:
                            children.setdefault(present[k], [None, None])[side] = slot
                            present.append(slot)
                        slot += 1
                    k += 1
                node = 0
                while True:
                    value = root[node]
                    if p < value and q < value:
                        node = children[node][0]
                    elif p > value and q > value:
                        node = children[node][1]
                    else:
                        return value
        """,
        "brute": """
            def solve(root, p, q):
                parent = {0: None}
                present, slot, k = [0], 1, 0
                while k < len(present) and slot < len(root):
                    for _ in range(2):
                        if slot < len(root) and root[slot] is not None:
                            parent[slot] = present[k]
                            present.append(slot)
                        slot += 1
                    k += 1
                def path(value):
                    node = [i for i in present if root[i] == value][0]
                    out = []
                    while node is not None:
                        out.append(node)
                        node = parent[node]
                    return out
                ancestors_p = path(p)
                for node in path(q):
                    if node in ancestors_p:
                        return root[node]
        """,
        "random_input": """
            def random_input(rng):
                values = rng.sample(range(1, 30), rng.randint(2, 9))
                tree = None
                def insert(node, value):
                    if node is None:
                        return [value, None, None]
                    side = 1 if value < node[0] else 2
                    node[side] = insert(node[side], value)
                    return node
                for value in values:
                    tree = insert(tree, value)
                out, level = [], [tree]
                while level:
                    next_level = []
                    for node in level:
                        if node is None:
                            out.append(None)
                        else:
                            out.append(node[0])
                            next_level += [node[1], node[2]]
                    level = next_level
                while out and out[-1] is None:
                    out.pop()
                p, q = rng.sample(values, 2)
                return {'root': out, 'p': p, 'q': q}
        """,
        "brief": make_brief(
            "cb-lowest-common-ancestor-in-binary-search-tree", "Lowest Common Ancestor in a Search Tree",
            "Can the candidate use the BST ordering to walk down from the root until p and q split, instead of a "
            "general-tree LCA.",
            ["**Walks down**: both smaller, go left; both larger, go right; otherwise this node is the answer.",
             "**Explains why the split point is the LCA.**",
             "**Handles one value being the ancestor of the other.**",
             "**States O(h) time and O(1) space** iteratively."],
            "ignores the BST property and searches the whole tree without saying why; misses the ancestor case.",
            "the BST walk, recursive or iterative, with complexity.",
            "the iterative O(1)-space walk with the reasoning, and the general binary-tree LCA contrasted.",
            "Record the root-to-node paths of p and q and find the last shared node: O(n).",
            "Walk from the root, following both values while they're on the same side. O(h) time, O(1) space.",
            "One value is the other's ancestor; both values on the same deep branch; the root as the answer.",
            "a correct general solution, or the BST walk with a hint.",
            "the BST walk unaided.",
            "all of Mid plus the general binary-tree version.",
        ),
    },
]
