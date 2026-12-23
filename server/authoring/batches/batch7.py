"""Batch 7: ten Easy problems (the first of the remaining NeetCode 250). See write_batch.py for the shape."""
import textwrap

from authoring.batches.briefs import make_brief


def joined(*parts):
    """Code pieces written at different indents, as one dedented source."""
    return "\n\n".join(textwrap.dedent(part).strip() for part in parts)


BUILD_TREE = """
    def build(values):
        if not values or values[0] is None:
            return None
        root = [values[0], None, None]
        present, slot, k = [root], 1, 0
        while k < len(present) and slot < len(values):
            for side in (1, 2):
                if slot < len(values) and values[slot] is not None:
                    child = [values[slot], None, None]
                    present[k][side] = child
                    present.append(child)
                slot += 1
            k += 1
        return root
"""

PROBLEMS = [
    {
        "slug": "cb-concatenation-of-array",
        "title": "List Followed by Itself",
        "text": "Given a list nums of length n, return a list of length 2n where position i and position i + n both "
                "hold nums[i]: nums followed by a second copy of itself.",
        "signature": "doubleList(nums: list of integers) -> list of integers",
        "constraints": ["1 <= nums.length <= 1000", "1 <= nums[i] <= 1000"],
        "examples": [
            {"input": {"nums": [1, 2, 1]}, "explanation": "1, 2, 1 is followed by another 1, 2, 1."},
            {"input": {"nums": [5]}, "explanation": "The single 5 appears twice."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                n = len(nums)
                answer = [0] * (2 * n)
                for i, value in enumerate(nums):
                    answer[i] = value
                    answer[i + n] = value
                return answer
        """,
        "brute": """
            def solve(nums):
                return nums + nums
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(1, 9) for _ in range(rng.randint(1, 6))]}
        """,
        "brief": make_brief(
            "cb-concatenation-of-array", "List Followed by Itself",
            "A warm-up: can the candidate build an output list with correct indexing and state its complexity.",
            ["**Places nums[i] at i and i + n**, or appends nums twice, without off-by-one errors.",
             "**States O(n) time and O(n) space** for the output.",
             "**Knows the language's built-in** (concatenation) and what it costs."],
            "index errors; returns a list of the wrong length.",
            "a correct solution with complexity stated.",
            "a correct solution, the index mapping explained, and a quick test on the examples.",
            "Append each value, then append each value again: O(n).",
            "Allocate 2n slots and fill positions i and i + n in one pass. O(n) time and space.",
            "A single element; repeated values.",
            "a correct solution.",
            "a correct solution quickly, with complexity.",
            "trivially correct; use the time to discuss in-place variants or memory.",
        ),
    },
    {
        "slug": "cb-duplicate-integer",
        "title": "Any Repeated Value",
        "text": "Given a list of integers nums, return true if any value appears at least twice, and false if every "
                "value is different.",
        "signature": "hasDuplicate(nums: list of integers) -> boolean",
        "constraints": ["1 <= nums.length <= 10^5", "-10^9 <= nums[i] <= 10^9"],
        "examples": [
            {"input": {"nums": [1, 2, 3, 1]}, "explanation": "1 appears twice."},
            {"input": {"nums": [1, 2, 3, 4]}, "explanation": "Every value is different."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                seen = set()
                for value in nums:
                    if value in seen:
                        return True
                    seen.add(value)
                return False
        """,
        "brute": """
            def solve(nums):
                return any(nums[i] == nums[j] for i in range(len(nums)) for j in range(i + 1, len(nums)))
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-5, 5) for _ in range(rng.randint(1, 7))]}
        """,
        "brief": make_brief(
            "cb-duplicate-integer", "Any Repeated Value",
            "Can the candidate trade space for time with a hash set, and compare it with sorting.",
            ["**Uses a set to remember values seen**, returning as soon as one repeats.",
             "**Compares with sorting** (O(n log n), O(1) extra space if in place) and the O(n^2) pair check.",
             "**States O(n) time and O(n) space** for the set approach."],
            "only the pair check, or sorts and then compares non-adjacent values.",
            "a correct set or sort solution with complexity.",
            "the set solution with the early exit and the space/time trade-off against sorting.",
            "Compare every pair: O(n^2).",
            "One pass with a hash set, returning on the first repeat. O(n) time, O(n) space.",
            "A single element; the repeat at the very end; negative values.",
            "a correct set or sort solution.",
            "the set solution unaided with the trade-off.",
            "all of Mid quickly, plus streaming or memory-limited variants.",
        ),
    },
    {
        "slug": "cb-longest-common-prefix",
        "title": "Longest Shared Prefix",
        "text": "Given a list of strings, return the longest string that every one of them starts with, or an empty "
                "string if they share no first letter.",
        "signature": "sharedPrefix(words: list of strings) -> string",
        "constraints": ["1 <= words.length <= 200", "0 <= words[i].length <= 200",
                        "words[i] contains only lowercase English letters"],
        "examples": [
            {"input": {"words": ["interview", "internet", "interval"]},
             "explanation": "All three begin with inter, and the next letters are v, n and v."},
            {"input": {"words": ["apple", "banana"]}, "explanation": "The first letters already differ."},
        ],
        "compare": "exact",
        "solve": """
            def solve(words):
                prefix = words[0]
                for word in words[1:]:
                    length = 0
                    while length < len(prefix) and length < len(word) and prefix[length] == word[length]:
                        length += 1
                    prefix = prefix[:length]
                return prefix
        """,
        "brute": """
            def solve(words):
                shortest = min(words, key=len)
                for length in range(len(shortest), -1, -1):
                    if all(word.startswith(shortest[:length]) for word in words):
                        return shortest[:length]
        """,
        "random_input": """
            def random_input(rng):
                base = ''.join(rng.choice('ab') for _ in range(rng.randint(0, 4)))
                words = [base[:rng.randint(0, len(base))] + ''.join(rng.choice('ab') for _ in range(rng.randint(0, 3)))
                         for _ in range(rng.randint(1, 4))]
                return {'words': words}
        """,
        "brief": make_brief(
            "cb-longest-common-prefix", "Longest Shared Prefix",
            "Can the candidate compare strings character by character and stop at the right moment, handling "
            "empty strings and a single word.",
            ["**Shrinks a running prefix** word by word, or scans column by column across all words.",
             "**Stops at the shortest word** and at the first mismatch.",
             "**States O(total characters) time** and O(1) extra space beyond the result.",
             "**Mentions alternatives** (sorting and comparing first and last, or a trie)."],
            "compares only the first two words; index errors on shorter words.",
            "a correct horizontal or vertical scan with complexity.",
            "a clean scan with edge cases and one alternative compared.",
            "Try every prefix length of the shortest word and test all words: O(S x min length).",
            "Vertical scan or a shrinking prefix: O(S) time, S the total number of characters.",
            "A single word (itself); an empty string in the list; no common first letter.",
            "a correct scan.",
            "a correct scan with edge cases.",
            "all of Mid plus a trie or sorting variant and when each helps.",
        ),
    },
    {
        "slug": "cb-majority-element",
        "title": "Majority Value",
        "text": "Given a list nums of length n, return the value that appears more than n / 2 times. Such a value "
                "always exists.",
        "signature": "majorityValue(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 5 * 10^4", "-10^9 <= nums[i] <= 10^9",
                        "One value appears more than n / 2 times"],
        "examples": [
            {"input": {"nums": [3, 2, 3]}, "explanation": "3 appears 2 times out of 3."},
            {"input": {"nums": [2, 2, 1, 1, 1, 2, 2]}, "explanation": "2 appears 4 times out of 7."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums):
                counts = {}
                for value in nums:
                    counts[value] = counts.get(value, 0) + 1
                return '' if max(counts.values()) * 2 > len(nums) else 'no value appears more than n / 2 times'
        """,
        "solve": """
            def solve(nums):
                candidate, count = None, 0
                for value in nums:
                    if count == 0:
                        candidate = value
                    count += 1 if value == candidate else -1
                return candidate
        """,
        "brute": """
            def solve(nums):
                for value in nums:
                    if nums.count(value) * 2 > len(nums):
                        return value
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 9)
                major = rng.randint(-3, 3)
                count = n // 2 + 1
                nums = [major] * count + [rng.randint(-3, 3) for _ in range(n - count)]
                rng.shuffle(nums)
                return {'nums': nums}
        """,
        "brief": make_brief(
            "cb-majority-element", "Majority Value",
            "Can the candidate go beyond counting with a hash map to the Boyer-Moore voting idea, and explain why "
            "it works.",
            ["**Counts with a hash map** as a correct first solution (O(n) time, O(n) space).",
             "**Or sorts and takes the middle element**, explaining why the majority must be there.",
             "**Explains Boyer-Moore voting**: pairing off different values never removes the majority entirely.",
             "**States O(n) time and O(1) space** for voting."],
            "returns the most frequent value without using the guarantee; O(n^2) counting.",
            "a hash-map or sort solution with complexity.",
            "Boyer-Moore voting with a clear correctness argument.",
            "Count each value by scanning the list: O(n^2).",
            "Boyer-Moore voting: keep a candidate and a counter. O(n) time, O(1) space.",
            "A single element; the majority at the end; negative values.",
            "a hash-map count.",
            "a hash map or sort, and discussion of the O(1)-space idea with a hint.",
            "Boyer-Moore unaided with the argument, plus the 'more than n/3' variant.",
        ),
    },
    {
        "slug": "cb-merge-strings-alternately",
        "title": "Interleave Two Words",
        "text": "Given two strings word1 and word2, build a new string by taking letters alternately from each, "
                "starting with word1. When one string runs out of letters, append the rest of the other. Return "
                "the result.",
        "signature": "interleave(word1: string, word2: string) -> string",
        "constraints": ["1 <= word1.length, word2.length <= 100", "Both contain only lowercase English letters"],
        "examples": [
            {"input": {"word1": "abc", "word2": "pqr"}, "explanation": "a, p, b, q, c, r alternate evenly."},
            {"input": {"word1": "ab", "word2": "pqrs"},
             "explanation": "After a, p, b, q the first word is used up, so rs is added at the end."},
        ],
        "compare": "exact",
        "solve": """
            def solve(word1, word2):
                letters = []
                i = j = 0
                while i < len(word1) or j < len(word2):
                    if i < len(word1):
                        letters.append(word1[i])
                        i += 1
                    if j < len(word2):
                        letters.append(word2[j])
                        j += 1
                return ''.join(letters)
        """,
        "brute": """
            def solve(word1, word2):
                common = min(len(word1), len(word2))
                return ''.join(a + b for a, b in zip(word1, word2)) + word1[common:] + word2[common:]
        """,
        "random_input": """
            def random_input(rng):
                return {'word1': ''.join(rng.choice('abc') for _ in range(rng.randint(1, 5))),
                        'word2': ''.join(rng.choice('xyz') for _ in range(rng.randint(1, 5)))}
        """,
        "brief": make_brief(
            "cb-merge-strings-alternately", "Interleave Two Words",
            "A warm-up on two-pointer iteration over sequences of different lengths.",
            ["**Advances two indices** and stops each one at its own string's end.",
             "**Appends the leftover tail** correctly.",
             "**Builds the result efficiently** (a list or builder rather than repeated string concatenation in "
             "languages where that is quadratic).",
             "**States O(m + n) time.**"],
            "stops at the shorter string and loses the tail; index errors.",
            "a correct two-index loop with complexity.",
            "a clean loop, the tail handled, and string-building cost mentioned.",
            "Zip the common part, then add both tails: O(m + n).",
            "Two indices advancing alternately until both strings are used. O(m + n) time.",
            "Equal lengths; one string much longer; single letters.",
            "a correct loop.",
            "a correct loop with the tail and complexity.",
            "trivially correct; mention efficient string building.",
        ),
    },
    {
        "slug": "cb-baseball-game",
        "title": "Score Keeper",
        "text": "You keep a list of scores, starting empty, and apply each operation in operations in order. An "
                "integer x records a new score x. \"+\" records a new score equal to the sum of the previous two "
                "scores. \"D\" records a new score equal to double the previous score. \"C\" removes the previous "
                "score. Return the sum of the scores left at the end.",
        "signature": "totalScore(operations: list of strings) -> integer",
        "constraints": ["1 <= operations.length <= 1000",
                        "Each operation is \"+\", \"D\", \"C\" or an integer between -3 * 10^4 and 3 * 10^4",
                        "\"+\" always has two previous scores, and \"D\" and \"C\" always have one"],
        "examples": [
            {"input": {"operations": ["5", "2", "C", "D", "+"]},
             "explanation": "The scores become 5, then 5 and 2, then 2 is removed, then 10 is added, then 15: "
                            "5 + 10 + 15 = 30."},
            {"input": {"operations": ["1", "C"]}, "explanation": "The only score is removed, leaving nothing."},
        ],
        "compare": "exact",
        "solve": """
            def solve(operations):
                scores = []
                for operation in operations:
                    if operation == '+':
                        scores.append(scores[-1] + scores[-2])
                    elif operation == 'D':
                        scores.append(2 * scores[-1])
                    elif operation == 'C':
                        scores.pop()
                    else:
                        scores.append(int(operation))
                return sum(scores)
        """,
        "brute": """
            def solve(operations):
                # replay from the start each time, keeping the record as a dict of position -> score
                record = {}
                order = []
                for operation in operations:
                    if operation == 'C':
                        del record[order.pop()]
                        continue
                    if operation == '+':
                        value = record[order[-1]] + record[order[-2]]
                    elif operation == 'D':
                        value = record[order[-1]] * 2
                    else:
                        value = int(operation)
                    key = len(record) + len(order) * 1000 + sum(1 for _ in order)
                    while key in record:
                        key += 1
                    record[key] = value
                    order.append(key)
                return sum(record.values())
        """,
        "random_input": """
            def random_input(rng):
                operations, count = [], 0
                for _ in range(rng.randint(1, 8)):
                    choices = ['number']
                    if count >= 1:
                        choices += ['D', 'C']
                    if count >= 2:
                        choices.append('+')
                    pick = rng.choice(choices)
                    if pick == 'number':
                        operations.append(str(rng.randint(-9, 9)))
                        count += 1
                    elif pick == 'C':
                        operations.append('C')
                        count -= 1
                    else:
                        operations.append(pick)
                        count += 1
                return {'operations': operations}
        """,
        "brief": make_brief(
            "cb-baseball-game", "Score Keeper",
            "Can the candidate pick a stack for 'look at and undo the most recent entries' and implement each rule "
            "exactly.",
            ["**Keeps the scores on a stack** and applies each operation to its top.",
             "**Implements every rule exactly**, including '+' using the two most recent and 'C' removing.",
             "**Parses negative integers** as scores, not operators.",
             "**States O(n) time and space.**"],
            "keeps only a running sum, so 'C' and '+' can't be applied; mis-parses negatives.",
            "a correct stack simulation with complexity.",
            "a clean stack simulation traced on the example, with negative numbers handled.",
            "Simulate with any list that supports removing the last score.",
            "A stack of scores; sum at the end. O(n) time, O(n) space.",
            "Negative scores; 'C' removing everything; '+' right after a 'C'.",
            "a correct simulation.",
            "the stack solution with all rules and negatives.",
            "trivially correct; may keep a running total to avoid the final sum.",
        ),
    },
    {
        "slug": "cb-binary-search",
        "title": "Find in a Sorted List",
        "text": "Given a list nums of distinct integers sorted in increasing order and an integer target, return the "
                "index of target in nums, or -1 if it is not there. Your solution must run in O(log n) time.",
        "signature": "findIndex(nums: list of integers, target: integer) -> integer",
        "constraints": ["1 <= nums.length <= 10^4", "-10^4 <= nums[i], target <= 10^4",
                        "nums is sorted in increasing order with no duplicates"],
        "examples": [
            {"input": {"nums": [-4, 1, 3, 7, 10], "target": 7}, "explanation": "7 is at index 3."},
            {"input": {"nums": [2, 5, 8], "target": 4}, "explanation": "4 is not in the list."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums, target):
                return '' if all(a < b for a, b in zip(nums, nums[1:])) else 'nums is not strictly increasing'
        """,
        "solve": """
            def solve(nums, target):
                low, high = 0, len(nums) - 1
                while low <= high:
                    middle = (low + high) // 2
                    if nums[middle] == target:
                        return middle
                    if nums[middle] < target:
                        low = middle + 1
                    else:
                        high = middle - 1
                return -1
        """,
        "brute": """
            def solve(nums, target):
                return nums.index(target) if target in nums else -1
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': sorted(rng.sample(range(-15, 15), rng.randint(1, 8))), 'target': rng.randint(-16, 16)}
        """,
        "brief": make_brief(
            "cb-binary-search", "Find in a Sorted List",
            "Can the candidate write a textbook binary search with correct bounds and termination.",
            ["**Maintains low and high** with a clear invariant and a matching loop condition.",
             "**Moves past the middle** (middle + 1 / middle - 1) so the loop always shrinks.",
             "**Returns -1** when the range empties.",
             "**States O(log n) time, O(1) space**, and avoids overflow in fixed-width languages."],
            "a linear scan; an infinite loop from not moving past the middle.",
            "a correct binary search, maybe after fixing bounds.",
            "a clean binary search with the invariant stated and edge cases traced.",
            "Scan the list: O(n).",
            "Binary search. O(log n) time, O(1) space.",
            "Target at either end; a one-element list; target outside the range.",
            "a correct binary search.",
            "a correct binary search with the invariant.",
            "all of Mid quickly, plus overflow-safe midpoints and lower/upper-bound variants.",
        ),
    },
    {
        "slug": "cb-sqrtx",
        "title": "Whole-Number Square Root",
        "text": "Given a non-negative integer x, return the square root of x rounded down to a whole number. Do not "
                "use a built-in square root or power function.",
        "signature": "floorSqrt(x: integer) -> integer",
        "constraints": ["0 <= x <= 2^31 - 1"],
        "examples": [
            {"input": {"x": 4}, "explanation": "2 * 2 = 4 exactly."},
            {"input": {"x": 8}, "explanation": "The square root of 8 is about 2.83, which rounds down to 2."},
        ],
        "compare": "exact",
        "solve": """
            def solve(x):
                low, high = 0, x
                while low < high:
                    middle = (low + high + 1) // 2
                    if middle * middle <= x:
                        low = middle
                    else:
                        high = middle - 1
                return low
        """,
        "brute": """
            def solve(x):
                root = 0
                while (root + 1) * (root + 1) <= x:
                    root += 1
                return root
        """,
        "random_input": """
            def random_input(rng):
                return {'x': rng.randint(0, 5000)}
        """,
        "brief": make_brief(
            "cb-sqrtx", "Whole-Number Square Root",
            "Can the candidate binary search over the answer (the largest r with r * r <= x) and handle the "
            "boundaries and overflow.",
            ["**Searches r in [0, x]** for the largest r with r * r <= x.",
             "**Uses an upper-middle** (or an equivalent update) so the loop terminates.",
             "**Avoids overflow** (comparing r with x / r, or wider integers) in fixed-width languages.",
             "**States O(log x) time**; may mention Newton's method."],
            "increments from 0 up to the root (O(sqrt x)) with no improvement; float sqrt despite the rule.",
            "a correct binary search with complexity.",
            "a clean search with the termination detail, overflow handled, and Newton's method mentioned.",
            "Increase r while (r + 1)^2 <= x: O(sqrt x).",
            "Binary search for the largest r with r^2 <= x. O(log x) time, O(1) space.",
            "x = 0 and 1; perfect squares; the largest x (overflow risk).",
            "a correct linear or binary search.",
            "binary search with correct termination.",
            "all of Mid plus overflow handling and Newton's method.",
        ),
    },
    {
        "slug": "cb-linked-list-cycle-detection",
        "title": "Loop in a Linked List",
        "text": "Given the head of a singly linked list, return true if following next pointers from the head ever "
                "reaches a node a second time (the list loops back on itself), and false if the list ends.",
        "signature": "hasLoop(head: head node of a singly linked list) -> boolean",
        "constraints": ["The examples write the list as its values from head to tail plus pos: the index of the node "
                        "the last node points back to, or -1 if the last node points to nothing. pos only "
                        "describes the example; the function receives just the head",
                        "The list has between 0 and 10^4 nodes", "-10^5 <= node value <= 10^5"],
        "examples": [
            {"input": {"head": [3, 2, 0, -4], "pos": 1},
             "explanation": "The last node, -4, points back to the node holding 2."},
            {"input": {"head": [1, 2], "pos": -1}, "explanation": "The list ends after the node holding 2."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(head, pos):
                return '' if -1 <= pos < len(head) else 'pos is not -1 or a node index'
        """,
        "solve": """
            def solve(head, pos):
                # build the list as next-indices, then walk it with slow and fast pointers
                following = [i + 1 for i in range(len(head))]
                if head:
                    following[-1] = pos if pos != -1 else None
                if not head:
                    return False
                slow = fast = 0
                while fast is not None and following[fast] is not None:
                    slow = following[slow]
                    fast = following[following[fast]]
                    if fast is not None and slow == fast:
                        return True
                return False
        """,
        "brute": """
            def solve(head, pos):
                return bool(head) and pos != -1
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(0, 6)
                return {'head': [rng.randint(-5, 5) for _ in range(n)], 'pos': rng.randint(-1, n - 1) if n else -1}
        """,
        "brief": make_brief(
            "cb-linked-list-cycle-detection", "Loop in a Linked List",
            "Can the candidate detect a cycle with Floyd's slow and fast pointers, and explain why they must meet.",
            ["**Uses a visited set** as a correct O(n)-space first solution.",
             "**Uses slow and fast pointers** (one and two steps) for O(1) space.",
             "**Explains why they meet** if there is a cycle (the gap shrinks by one each step).",
             "**Guards fast and fast.next** against the list ending."],
            "checks for repeated values instead of repeated nodes; null-pointer errors on the fast pointer.",
            "a visited-set solution, or Floyd's with complexity.",
            "Floyd's with the meeting argument, and how to find the cycle's start if asked.",
            "Store every visited node in a set and report a revisit: O(n) time, O(n) space.",
            "Floyd's cycle detection with slow and fast pointers. O(n) time, O(1) space.",
            "Empty list; one node pointing to itself; a cycle back to the head; no cycle.",
            "a visited-set solution.",
            "Floyd's with a hint, guards correct.",
            "Floyd's unaided with the proof and the cycle-start follow-up.",
        ),
    },
    {
        "slug": "cb-binary-tree-inorder-traversal",
        "title": "In-Order Tree Walk",
        "text": "Given the root of a binary tree, return its values in in-order: for every node, all of its left "
                "subtree's values, then the node's own value, then all of its right subtree's values.",
        "signature": "inorder(root: root node of a binary tree) -> list of integers",
        "constraints": ["The examples write the tree in level order, with null for a missing child",
                        "The tree has between 0 and 100 nodes", "-100 <= node value <= 100"],
        "examples": [
            {"input": {"root": [1, None, 2, 3]},
             "explanation": "1 has no left subtree, so it comes first; then 2's left child 3, then 2."},
            {"input": {"root": [4, 2, 6, 1, 3]},
             "explanation": "The left subtree gives 1, 2, 3, then the root 4, then 6."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(root):
                return draw_tree(root)
        """,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                values, stack, node = [], [], build(root)
                while stack or node is not None:
                    while node is not None:
                        stack.append(node)
                        node = node[1]
                    node = stack.pop()
                    values.append(node[0])
                    node = node[2]
                return values
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                def walk(node):
                    if node is None:
                        return []
                    return walk(node[1]) + [node[0]] + walk(node[2])
                return walk(build(root))
        """),
        "random_input": """
            def random_input(rng):
                def grow(depth):
                    if depth == 0 or rng.random() < 0.3:
                        return None
                    return [rng.randint(-9, 9), grow(depth - 1), grow(depth - 1)]
                tree = grow(rng.randint(0, 5))
                values, level = [], [tree]
                while level:
                    next_level = []
                    for node in level:
                        if node is None:
                            values.append(None)
                        else:
                            values.append(node[0])
                            next_level += [node[1], node[2]]
                    level = next_level
                while values and values[-1] is None:
                    values.pop()
                return {'root': values}
        """,
        "brief": make_brief(
            "cb-binary-tree-inorder-traversal", "In-Order Tree Walk",
            "Can the candidate traverse a tree recursively and, as the real test, iteratively with an explicit "
            "stack.",
            ["**Writes the recursive traversal** with the left, node, right order.",
             "**Writes the iterative version**: push left children, pop, record, go right.",
             "**States O(n) time and O(h) space**, and why the iterative version helps on deep trees.",
             "**May mention Morris traversal** for O(1) space."],
            "visits in the wrong order; the iterative version loses nodes or loops.",
            "a correct recursive traversal and an iterative attempt.",
            "both versions correct and explained, with Morris traversal named as an option.",
            "Recursive traversal: O(n) time, O(h) stack.",
            "Iterative traversal with an explicit stack. O(n) time, O(h) space.",
            "Empty tree; left-only or right-only chains; a single node.",
            "a correct recursive traversal.",
            "both recursive and iterative versions.",
            "both versions plus Morris traversal and its trade-offs.",
        ),
    },
]
