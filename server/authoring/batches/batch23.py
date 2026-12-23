"""Batch 23: ten Hard problems (arrays, an interactive search, linked lists, class design, greedy and game DP). See
write_batch.py for the shape; class design uses the operations format (batch10.py)."""
import textwrap

from authoring.batches.briefs import make_brief


def joined(*parts):
    """Code pieces written at different indents, as one dedented source."""
    return "\n\n".join(textwrap.dedent(part).strip() for part in parts)


OPERATIONS_FORMAT = ("The examples list the calls in order as operations, with each call's arguments in arguments; the "
                     "first operation creates the object, and the result lists every call's return value, null when it "
                     "returns nothing")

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

SERIALIZE_TREE = """
    def serialize(tree):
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
        return values
"""

PROBLEMS = [
    {
        "slug": "cb-first-missing-positive",
        "title": "Smallest Missing Positive",
        "text": "Given an unsorted list of integers nums, return the smallest positive integer that does not appear in "
                "it. Your solution must run in O(n) time and use O(1) extra memory.",
        "signature": "firstMissingPositive(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 10^5", "-2^31 <= nums[i] <= 2^31 - 1"],
        "examples": [
            {"input": {"nums": [2, 3, 7, 1]}, "explanation": "1, 2 and 3 are all there, so 4 is the first missing."},
            {"input": {"nums": [5, 6]}, "explanation": "1 is missing."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                n = len(nums)
                for i in range(n):
                    while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
                        target = nums[i] - 1
                        nums[i], nums[target] = nums[target], nums[i]
                for i in range(n):
                    if nums[i] != i + 1:
                        return i + 1
                return n + 1
        """,
        "brute": """
            def solve(nums):
                present = set(nums)
                k = 1
                while k in present:
                    k += 1
                return k
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-3, 8) for _ in range(rng.randint(1, 8))]}
        """,
        "brief": make_brief(
            "cb-first-missing-positive", "Smallest Missing Positive",
            "Can the candidate meet O(n) time and O(1) space by using the array itself as a hash table: placing each "
            "value v in 1..n at index v - 1.",
            ["**Notes the answer is in 1..n + 1.**",
             "**Cyclic placement**: swap each in-range value to its home index until it's there or a duplicate "
             "blocks it.",
             "**Or marks presence by negating** after clearing out-of-range values.",
             "**Explains the O(n) bound** (each swap places a value permanently)."],
            "sorts (O(n log n)) or uses a set (O(n) space) without addressing the constraint.",
            "a set-based solution, then the in-place idea with hints.",
            "cyclic placement or negation marking, with the amortized O(n) argument.",
            "A set of values and a counter: O(n) space.",
            "Cyclic placement into index v - 1, then scan. O(n) time, O(1) extra space.",
            "No positives (1); 1..n all present (n + 1); duplicates; large values.",
            "a set-based solution with the constraint discussed.",
            "the in-place idea with hints.",
            "the in-place solution unaided.",
        ),
    },
    {
        "slug": "cb-median-of-two-sorted-arrays",
        "title": "Median of Two Sorted Lists",
        "text": "Given two lists nums1 and nums2, each sorted in non-decreasing order, return the median of all their "
                "values combined: the middle value, or the average of the two middle values when the total count is "
                "even. Your solution must run in O(log(m + n)) time.",
        "signature": "findMedianSortedArrays(nums1: list of integers, nums2: list of integers) -> number",
        "constraints": ["0 <= m, n <= 1000", "1 <= m + n <= 2000", "-10^6 <= values <= 10^6",
                        "Both lists are sorted in non-decreasing order"],
        "examples": [
            {"input": {"nums1": [1, 4], "nums2": [2, 3]}, "explanation": "Combined, 1, 2, 3, 4: the middle pair averages 2.5."},
            {"input": {"nums1": [5], "nums2": []}, "explanation": "The only value is 5."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums1, nums2):
                if nums1 != sorted(nums1) or nums2 != sorted(nums2):
                    return 'a list is not sorted'
                return '' if nums1 or nums2 else 'both lists are empty'
        """,
        "solve": """
            def solve(nums1, nums2):
                a, b = (nums1, nums2) if len(nums1) <= len(nums2) else (nums2, nums1)
                m, n = len(a), len(b)
                half = (m + n + 1) // 2
                low, high = 0, m
                infinity = float('inf')
                while True:
                    i = (low + high) // 2
                    j = half - i
                    a_left = a[i - 1] if i > 0 else -infinity
                    a_right = a[i] if i < m else infinity
                    b_left = b[j - 1] if j > 0 else -infinity
                    b_right = b[j] if j < n else infinity
                    if a_left <= b_right and b_left <= a_right:
                        if (m + n) % 2:
                            return float(max(a_left, b_left))
                        return (max(a_left, b_left) + min(a_right, b_right)) / 2
                    if a_left > b_right:
                        high = i - 1
                    else:
                        low = i + 1
        """,
        "brute": """
            def solve(nums1, nums2):
                values = sorted(nums1 + nums2)
                n = len(values)
                if n % 2:
                    return float(values[n // 2])
                return (values[n // 2 - 1] + values[n // 2]) / 2
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    a = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 5)))
                    b = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 5)))
                    if a or b:
                        return {'nums1': a, 'nums2': b}
        """,
        "brief": make_brief(
            "cb-median-of-two-sorted-arrays", "Median of Two Sorted Lists",
            "Can the candidate binary search a partition of the shorter list so that the left halves together hold "
            "the smaller half of all values.",
            ["**Searches the cut position in the shorter list**; the other cut follows from the half size.",
             "**Checks the cross conditions** (left max of each <= right min of the other) and moves the cut.",
             "**Handles empty sides** with infinities, and odd versus even totals.",
             "**States O(log min(m, n)).**"],
            "merges both lists (O(m + n)) and presents it as meeting the requirement; off-by-one in the partition.",
            "the O(m + n) merge, or the partition search with bugs fixed.",
            "the partition search with the invariant explained and edge cases traced.",
            "Merge the lists until the middle: O(m + n).",
            "Binary search the partition of the shorter list. O(log min(m, n)).",
            "One list empty; all of one list smaller; duplicates across lists; even and odd totals.",
            "the merge approach with understanding of the target.",
            "the partition search with heavy hints.",
            "the partition search unaided.",
        ),
    },
    {
        "slug": "cb-find-in-mountain-array",
        "title": "Find a Value in a Mountain",
        "text": "A mountain array strictly increases to a single peak and then strictly decreases, with the peak not at "
                "either end. You can't read it directly: you may only call length() and get(index), and at most 100 "
                "calls to get. Return the smallest index whose value is target, or -1 if target isn't there.",
        "signature": "findInMountainArray(target: integer, mountain: mountain array, read through get(index) and "
                     "length()) -> integer",
        "constraints": ["The examples write the mountain array as a list so the answer can be checked; your function "
                        "reads it only through get and length",
                        "3 <= length <= 10^4", "0 <= values, target <= 10^9", "At most 100 calls to get"],
        "examples": [
            {"input": {"target": 3, "mountain": [1, 3, 5, 4, 3, 2]},
             "explanation": "3 appears at index 1 on the way up and index 4 on the way down; the smaller index is 1."},
            {"input": {"target": 6, "mountain": [1, 5, 2]}, "explanation": "6 is higher than the peak, 5."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(target, mountain):
                n = len(mountain)
                peak = mountain.index(max(mountain))
                if n < 3 or peak in (0, n - 1):
                    return 'not a mountain'
                if any(mountain[i] >= mountain[i + 1] for i in range(peak)) or \\
                        any(mountain[i] <= mountain[i + 1] for i in range(peak, n - 1)):
                    return 'not strictly up then strictly down'
                return ''
        """,
        "solve": """
            def solve(target, mountain):
                calls = [0]
                def get(index):
                    calls[0] += 1
                    return mountain[index]
                n = len(mountain)
                low, high = 0, n - 1
                while low < high:
                    middle = (low + high) // 2
                    if get(middle) < get(middle + 1):
                        low = middle + 1
                    else:
                        high = middle
                peak = low
                def search(low, high, ascending):
                    while low <= high:
                        middle = (low + high) // 2
                        value = get(middle)
                        if value == target:
                            return middle
                        if (value < target) == ascending:
                            low = middle + 1
                        else:
                            high = middle - 1
                    return -1
                found = search(0, peak, True)
                if found == -1:
                    found = search(peak + 1, n - 1, False)
                return found if calls[0] <= 100 else -2  # -2 flags too many calls
        """,
        "brute": """
            def solve(target, mountain):
                return mountain.index(target) if target in mountain else -1
        """,
        "random_input": """
            def random_input(rng):
                n = rng.choice([3, 4, 5, 8, rng.randint(3, 5000)])
                peak = rng.randint(1, n - 2)
                up = sorted(rng.sample(range(0, 3 * n), peak)) + [4 * n]
                down = sorted(rng.sample(range(0, 4 * n), n - peak - 1), reverse=True)
                mountain = up + down
                target = rng.choice(mountain + [rng.randint(0, 3 * n)])
                return {'target': target, 'mountain': mountain}
        """,
        "brief": make_brief(
            "cb-find-in-mountain-array", "Find a Value in a Mountain",
            "Can the candidate chain three binary searches (peak, ascending side, descending side) within a strict "
            "call budget.",
            ["**Finds the peak** by comparing get(mid) with get(mid + 1).",
             "**Searches the ascending side first** (for the smallest index), then the descending side with the "
             "comparison reversed.",
             "**Counts calls**: about 3 log2(10^4) ~ 42, under the 100 limit.",
             "**Avoids repeated get calls** for the same index where it matters."],
            "a linear scan (exceeds the call limit); searches the descending side first and returns a larger index.",
            "three correct binary searches.",
            "the three searches with the call-count reasoning and the smallest-index rule.",
            "Read every value: O(n) calls, over the limit.",
            "Binary search for the peak, then each side. O(log n) calls.",
            "Target at the peak; target on both sides; target missing; the smallest mountain (length 3).",
            "the idea with heavy hints.",
            "the three searches with hints.",
            "all three searches unaided with the call budget.",
        ),
    },
    {
        "slug": "cb-reverse-nodes-in-k-group",
        "title": "Reverse a List in Groups of k",
        "text": "Given the head of a linked list and an integer k, reverse the nodes in each consecutive group of k, "
                "starting from the head. If fewer than k nodes remain at the end, leave them as they are. Change the "
                "links, not the values, and return the head.",
        "signature": "reverseKGroup(head: head node of a linked list, k: integer) -> head node of the list",
        "constraints": ["The examples write a linked list as its values from head to tail",
                        "1 <= k <= the number of nodes <= 5000", "0 <= node value <= 1000"],
        "examples": [
            {"input": {"head": [1, 2, 3, 4, 5, 6, 7], "k": 3},
             "explanation": "1, 2, 3 and 4, 5, 6 are reversed, and the leftover 7 stays."},
            {"input": {"head": [1, 2], "k": 2}, "explanation": "The single full group is reversed."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(head, k):
                return '' if 1 <= k <= len(head) else 'k out of range'
        """,
        "solve": """
            def solve(head, k):
                # nodes as [value, next] with a dummy in front; reverse each full group in place
                dummy = [None, None]
                tail = dummy
                for value in head:
                    tail[1] = [value, None]
                    tail = tail[1]
                before = dummy
                while True:
                    probe = before
                    for _ in range(k):
                        probe = probe[1]
                        if probe is None:
                            break
                    if probe is None:
                        break
                    first = before[1]
                    current = first[1]
                    for _ in range(k - 1):
                        moved = current
                        current = current[1]
                        first[1] = current
                        moved[1] = before[1]
                        before[1] = moved
                    before = first
                values, node = [], dummy[1]
                while node is not None:
                    values.append(node[0])
                    node = node[1]
                return values
        """,
        "brute": """
            def solve(head, k):
                result = []
                for start in range(0, len(head), k):
                    group = head[start:start + k]
                    result += group[::-1] if len(group) == k else group
                return result
        """,
        "random_input": """
            def random_input(rng):
                head = [rng.randint(0, 9) for _ in range(rng.randint(1, 9))]
                return {'head': head, 'k': rng.randint(1, len(head))}
        """,
        "brief": make_brief(
            "cb-reverse-nodes-in-k-group", "Reverse a List in Groups of k",
            "Can the candidate reverse fixed-size groups in place and reconnect them, leaving a short tail alone.",
            ["**Checks that k nodes remain** before reversing a group.",
             "**Reverses each group** and reconnects the previous group's tail to the new group head.",
             "**Uses a dummy head** to simplify the first group.",
             "**States O(n) time and O(1) space.**"],
            "reverses the leftover tail; loses links between groups; copies values into an array.",
            "a correct group reversal, maybe recursive (O(n / k) stack).",
            "the iterative in-place version with the reconnection traced.",
            "Copy values out, reverse slices, write back: O(n) extra space.",
            "Iterative group reversal with a dummy head. O(n) time, O(1) space.",
            "k = 1 (unchanged); k equal to the length; a leftover tail.",
            "a correct solution with help on reconnection.",
            "the in-place reversal with hints.",
            "the in-place reversal unaided.",
        ),
    },
    {
        "slug": "cb-lfu-cache",
        "title": "Least Frequently Used Cache",
        "text": "Design a class LFUCache with a fixed capacity. LFUCache(capacity) creates an empty cache. get(key) returns "
                "the value for key, or -1 if it isn't stored. put(key, value) stores or updates the value; if adding a "
                "new key makes the cache hold more than capacity keys, it first removes the key used least often, and "
                "among keys used equally often, the one used least recently. Each get or put of a key counts as one use. "
                "Both operations must take O(1) average time.",
        "signature": "class LFUCache { LFUCache(capacity: integer); get(key: integer) -> integer; put(key: integer, "
                     "value: integer) }",
        "constraints": [OPERATIONS_FORMAT, "1 <= capacity <= 10^4", "0 <= key <= 10^5", "0 <= value <= 10^9",
                        "At most 2 * 10^5 calls"],
        "examples": [
            {"input": {"operations": ["LFUCache", "put", "put", "get", "put", "get", "get", "put", "get", "get"],
                       "arguments": [[2], [1, 10], [2, 20], [2], [3, 30], [1], [3], [4, 40], [2], [4]]},
             "explanation": "Key 1 is used least, so adding 3 removes it; later 2 and 3 are tied at two uses, and 2 "
                            "was used less recently, so adding 4 removes 2."},
            {"input": {"operations": ["LFUCache", "put", "put", "get"], "arguments": [[1], [5, 1], [6, 2], [5]]},
             "explanation": "With room for one key, adding 6 removes 5."},
        ],
        "compare": "exact",
        "solve": """
            class LFUCache:
                def __init__(self, capacity):
                    self.capacity = capacity
                    self.values, self.counts = {}, {}
                    self.buckets = {}  # count -> dict of keys in recency order (insertion order)
                    self.lowest = 0

                def _touch(self, key):
                    count = self.counts[key]
                    del self.buckets[count][key]
                    if not self.buckets[count]:
                        del self.buckets[count]
                        if self.lowest == count:
                            self.lowest += 1
                    self.counts[key] = count + 1
                    self.buckets.setdefault(count + 1, {})[key] = True

                def get(self, key):
                    if key not in self.values:
                        return -1
                    self._touch(key)
                    return self.values[key]

                def put(self, key, value):
                    if key in self.values:
                        self.values[key] = value
                        self._touch(key)
                        return
                    if len(self.values) >= self.capacity:
                        bucket = self.buckets[self.lowest]
                        oldest = next(iter(bucket))
                        del bucket[oldest]
                        if not bucket:
                            del self.buckets[self.lowest]
                        del self.values[oldest]
                        del self.counts[oldest]
                    self.values[key] = value
                    self.counts[key] = 1
                    self.buckets.setdefault(1, {})[key] = True
                    self.lowest = 1

            def solve(operations, arguments):
                cache, results = LFUCache(*arguments[0]), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(cache.get(*args) if name == 'get' else cache.put(*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                capacity, values, uses, last, clock, results = arguments[0][0], {}, {}, {}, 0, [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    clock += 1
                    key = args[0]
                    if name == 'get':
                        if key in values:
                            uses[key] += 1
                            last[key] = clock
                            results.append(values[key])
                        else:
                            results.append(-1)
                        continue
                    if key not in values and len(values) >= capacity:
                        victim = min(values, key=lambda k: (uses[k], last[k]))
                        del values[victim], uses[victim], last[victim]
                    values[key] = args[1]
                    uses[key] = uses.get(key, 0) + 1
                    last[key] = clock
                    results.append(None)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['LFUCache'], [[rng.randint(1, 3)]]
                for _ in range(rng.randint(1, 12)):
                    if rng.random() < 0.5:
                        operations.append('put')
                        arguments.append([rng.randint(0, 4), rng.randint(0, 9)])
                    else:
                        operations.append('get')
                        arguments.append([rng.randint(0, 4)])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-lfu-cache", "Least Frequently Used Cache",
            "Can the candidate keep keys grouped by use count, each group in recency order, plus the current minimum "
            "count, so every operation is O(1).",
            ["**Maps key -> (value, count)** and count -> keys in recency order (linked list or ordered map).",
             "**Tracks the minimum count**, resetting it to 1 on inserts and bumping it when its group empties.",
             "**Evicts the least recent key of the minimum-count group.**",
             "**Handles updates** as a use without eviction."],
            "a heap with stale entries and no recency tie-break; O(n) scans to find the victim.",
            "a correct design, maybe O(log n) with a heap of (count, time).",
            "the O(1) count-bucket design with the minimum-count bookkeeping explained.",
            "Scan all keys for the (count, last use) minimum on eviction: O(n).",
            "Count buckets with recency order plus a minimum-count pointer. O(1) per operation.",
            "Capacity 1; updating an existing key; ties broken by recency.",
            "a working design with help.",
            "the O(log n) heap design, or buckets with hints.",
            "the O(1) bucket design unaided.",
        ),
    },
    {
        "slug": "cb-serialize-and-deserialize-binary-tree",
        "title": "Serialize and Deserialize a Binary Tree",
        "text": "Design two functions: serialize(root) turns a binary tree into a string, and deserialize(data) rebuilds "
                "exactly the same tree from that string. Any string format is fine as long as the round trip restores "
                "the same shape and values. Return the root of deserialize(serialize(root)).",
        "signature": "serialize(root: root node of a binary tree) -> string; deserialize(data: string) -> root node",
        "constraints": ["The examples write a tree in level order, with null for a missing child, and the result the "
                        "same way without trailing nulls",
                        "The tree has between 0 and 10^4 nodes", "-1000 <= node value <= 1000"],
        "examples": [
            {"input": {"root": [5, 3, 8, None, 4]}, "explanation": "The round trip restores the same tree."},
            {"input": {"root": []}, "explanation": "An empty tree round-trips to an empty tree."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(root):
                return draw_tree(root)
        """,
        "diagram_examples": [0],
        "solve": joined(BUILD_TREE, SERIALIZE_TREE, """
            def encode(tree):
                out, stack = [], [tree]
                while stack:
                    node = stack.pop()
                    if node is None:
                        out.append('#')
                    else:
                        out.append(str(node[0]))
                        stack += [node[2], node[1]]
                return ','.join(out)

            def decode(data):
                tokens = data.split(',')
                position = [0]
                def read():
                    token = tokens[position[0]]
                    position[0] += 1
                    if token == '#':
                        return None
                    return [int(token), read(), read()]
                return read()

            def solve(root):
                return serialize(decode(encode(build(root))))
        """),
        "brute": """
            def solve(root):
                return list(root)
        """,
        "random_input": """
            def random_input(rng):
                def grow(depth):
                    if depth == 0 or rng.random() < 0.3:
                        return None
                    return [rng.randint(-20, 20), grow(depth - 1), grow(depth - 1)]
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
            "cb-serialize-and-deserialize-binary-tree", "Serialize and Deserialize a Binary Tree",
            "Can the candidate design an unambiguous encoding that records missing children, and parse it back.",
            ["**Records null markers** so the shape is recoverable (pre-order with '#', or level order).",
             "**Separates values unambiguously** (negative and multi-digit values).",
             "**Deserializes with a pointer or queue** matching the encoding order.",
             "**States O(n) for both directions.**"],
            "serializes only values (shape lost); in-order alone (ambiguous); digit-by-digit parsing errors.",
            "a working pre-order or level-order codec.",
            "a codec with the null-marker reasoning and an iterative parse for deep trees.",
            "Store values with explicit child positions (more space).",
            "Pre-order with null markers, parsed recursively or with a stack. O(n).",
            "Empty tree; negative values; a deep one-sided tree.",
            "a working codec with help on nulls.",
            "a codec unaided.",
            "all of Mid plus a compact or BST-specific encoding.",
        ),
    },
    {
        "slug": "cb-find-median-in-a-data-stream",
        "title": "Median of a Number Stream",
        "text": "Design a class MedianFinder. MedianFinder() starts empty. addNum(num) adds a number. findMedian() returns "
                "the median of all numbers added so far: the middle one, or the average of the two middle ones when the "
                "count is even. addNum should take O(log n) time and findMedian O(1).",
        "signature": "class MedianFinder { MedianFinder(); addNum(num: integer); findMedian() -> number }",
        "constraints": [OPERATIONS_FORMAT, "-10^5 <= num <= 10^5", "At most 5 * 10^4 calls",
                        "findMedian is only called after at least one addNum"],
        "examples": [
            {"input": {"operations": ["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"],
                       "arguments": [[], [1], [2], [], [3], []]},
             "explanation": "With 1 and 2 the median is 1.5; after adding 3 it is 2."},
            {"input": {"operations": ["MedianFinder", "addNum", "findMedian"], "arguments": [[], [-4], []]},
             "explanation": "A single number is its own median."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                added = 0
                for name in operations[1:]:
                    if name == 'addNum':
                        added += 1
                    elif added == 0:
                        return 'findMedian before any addNum'
                return ''
        """,
        "solve": """
            import heapq

            class MedianFinder:
                def __init__(self):
                    self.low, self.high = [], []  # max-heap (negated) of the lower half, min-heap of the upper half

                def addNum(self, num):
                    heapq.heappush(self.low, -num)
                    heapq.heappush(self.high, -heapq.heappop(self.low))
                    if len(self.high) > len(self.low):
                        heapq.heappush(self.low, -heapq.heappop(self.high))

                def findMedian(self):
                    if len(self.low) > len(self.high):
                        return float(-self.low[0])
                    return (-self.low[0] + self.high[0]) / 2

            def solve(operations, arguments):
                finder, results = MedianFinder(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(finder.addNum(*args) if name == 'addNum' else finder.findMedian())
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                values, results = [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'addNum':
                        values.append(args[0])
                        results.append(None)
                    else:
                        ordered, n = sorted(values), len(values)
                        results.append(float(ordered[n // 2]) if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments, added = ['MedianFinder'], [[]], 0
                for _ in range(rng.randint(1, 10)):
                    name = rng.choice(['addNum', 'addNum'] + (['findMedian'] if added else []))
                    operations.append(name)
                    arguments.append([rng.randint(-9, 9)] if name == 'addNum' else [])
                    added += name == 'addNum'
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-find-median-in-a-data-stream", "Median of a Number Stream",
            "Can the candidate keep two heaps (a max-heap of the lower half and a min-heap of the upper half) "
            "balanced so the median is always at their tops.",
            ["**Two heaps** split the numbers into lower and upper halves.",
             "**Rebalances** so sizes differ by at most one, with every lower value <= every upper value.",
             "**Median from the tops**: one top for odd counts, the average for even.",
             "**States O(log n) add, O(1) median.**"],
            "sorts on every findMedian; keeps one heap; doesn't maintain the ordering between halves.",
            "a correct two-heap design.",
            "the two heaps with the invariant explained, plus follow-ups (bounded values, outliers).",
            "Keep a sorted list (insertion O(n)), or sort on every query.",
            "Two heaps. O(log n) per add, O(1) per median.",
            "One number; negative numbers; equal numbers; alternating extremes.",
            "a sorted-list design with a hint toward heaps.",
            "the two heaps unaided.",
            "all of Mid plus the follow-ups.",
        ),
    },
    {
        "slug": "cb-ipo",
        "title": "Maximize Capital Over Projects",
        "text": "You start with capital w and can finish at most k projects, each at most once. Project i needs at least "
                "capital[i] to start, and finishing it adds profits[i] to your capital (nothing is spent). Choose the "
                "projects in any order, and return the largest capital you can end with.",
        "signature": "findMaximizedCapital(k: integer, w: integer, profits: list of integers, capital: list of "
                     "integers) -> integer",
        "constraints": ["1 <= k <= 10^5", "0 <= w <= 10^9", "1 <= profits.length == capital.length <= 10^5",
                        "0 <= profits[i] <= 10^4", "0 <= capital[i] <= 10^9"],
        "examples": [
            {"input": {"k": 2, "w": 1, "profits": [2, 5, 3], "capital": [0, 4, 1]},
             "explanation": "With 1, take project 2 for +3 to reach 4; that unlocks project 1, worth +5, for 9."},
            {"input": {"k": 1, "w": 0, "profits": [5], "capital": [1]},
             "explanation": "The only project needs 1, and you have 0."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(k, w, profits, capital):
                projects = sorted(zip(capital, profits))
                available, i = [], 0
                for _ in range(k):
                    while i < len(projects) and projects[i][0] <= w:
                        heapq.heappush(available, -projects[i][1])
                        i += 1
                    if not available:
                        break
                    w -= heapq.heappop(available)
                return w
        """,
        "brute": """
            def solve(k, w, profits, capital):
                best = w
                def search(current, used, left):
                    nonlocal best
                    best = max(best, current)
                    if left == 0:
                        return
                    for i in range(len(profits)):
                        if i not in used and capital[i] <= current:
                            search(current + profits[i], used | {i}, left - 1)
                search(w, frozenset(), k)
                return best
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 5)
                return {'k': rng.randint(1, 4), 'w': rng.randint(0, 3), 'profits': [rng.randint(0, 5) for _ in range(n)],
                        'capital': [rng.randint(0, 6) for _ in range(n)]}
        """,
        "brief": make_brief(
            "cb-ipo", "Maximize Capital Over Projects",
            "Can the candidate see that, since capital only grows, the best move is always the most profitable "
            "affordable project, managed with a sort and a max-heap.",
            ["**Sorts projects by required capital.**",
             "**Pushes newly affordable projects into a max-heap of profits**, then takes the top.",
             "**Explains why greedy is optimal** (profits never reduce capital).",
             "**Stops early** when nothing is affordable. O(n log n + k log n)."],
            "takes the cheapest project; rescans everything each round (O(n k)).",
            "the greedy with rescanning, correct.",
            "sort plus heap with the greedy argument.",
            "Try every sequence of projects: exponential.",
            "Sort by capital, max-heap of affordable profits, k rounds. O(n log n).",
            "Nothing affordable; k larger than the number of projects; zero-profit projects.",
            "the greedy with heavy hints.",
            "the greedy with a heap after a hint.",
            "sort plus heap unaided with the proof.",
        ),
    },
    {
        "slug": "cb-stone-game-iii",
        "title": "Taking One to Three Stones",
        "text": "Stones stand in a row with values stoneValue (which may be negative). Alice and Bob take turns, Alice "
                "first; on each turn a player takes the first 1, 2 or 3 remaining stones and adds their values to their "
                "score. When no stones remain, the higher score wins. Assuming both play as well as possible, return "
                "\"Alice\", \"Bob\" or \"Tie\".",
        "signature": "stoneGameIII(stoneValue: list of integers) -> string",
        "constraints": ["1 <= stoneValue.length <= 5 * 10^4", "-1000 <= stoneValue[i] <= 1000"],
        "examples": [
            {"input": {"stoneValue": [3, -1, 4]}, "explanation": "Taking all three stones gives Alice 6 and Bob nothing."},
            {"input": {"stoneValue": [-1, 1]},
             "explanation": "Taking both stones ties at 0; taking only the -1 would let Bob take the 1 and win."},
        ],
        "compare": "exact",
        "solve": """
            def solve(stoneValue):
                n = len(stoneValue)
                lead = [0] * (n + 3)  # lead[i]: best score difference for the player to move from stone i on
                for i in range(n - 1, -1, -1):
                    taken, best = 0, None
                    for count in range(1, 4):
                        if i + count > n:
                            break
                        taken += stoneValue[i + count - 1]
                        option = taken - lead[i + count]
                        best = option if best is None else max(best, option)
                    lead[i] = best
                return 'Alice' if lead[0] > 0 else 'Bob' if lead[0] < 0 else 'Tie'
        """,
        "brute": """
            def solve(stoneValue):
                n = len(stoneValue)
                def play(i, alice, bob, alice_turn):
                    # returns the final (alice, bob) under best play by each player for themselves
                    if i == n:
                        return alice, bob
                    outcomes = []
                    for count in range(1, 4):
                        if i + count > n:
                            break
                        gained = sum(stoneValue[i:i + count])
                        if alice_turn:
                            outcomes.append(play(i + count, alice + gained, bob, False))
                        else:
                            outcomes.append(play(i + count, alice, bob + gained, True))
                    if alice_turn:
                        return max(outcomes, key=lambda o: o[0] - o[1])
                    return max(outcomes, key=lambda o: o[1] - o[0])
                alice, bob = play(0, 0, 0, True)
                return 'Alice' if alice > bob else 'Bob' if bob > alice else 'Tie'
        """,
        "random_input": """
            def random_input(rng):
                return {'stoneValue': [rng.randint(-4, 4) for _ in range(rng.randint(1, 7))]}
        """,
        "brief": make_brief(
            "cb-stone-game-iii", "Taking One to Three Stones",
            "Can the candidate write a suffix DP on score difference for a two-player game, handling negative "
            "values.",
            ["**dp[i] = best score difference for the player to move from stone i**: max over taking 1-3 of "
             "(sum taken - dp[next]).",
             "**Bottom-up from the end** in O(n) time, O(1) space with a rolling window.",
             "**Maps the sign of dp[0] to the winner**, including ties.",
             "**Handles negative stones** (taking more isn't always better)."],
            "greedy take-the-most-valuable; ignores the opponent's response.",
            "a correct memoized minimax.",
            "the bottom-up difference DP with O(1) space.",
            "Minimax recursion without memoization: exponential.",
            "Suffix DP on score difference. O(n) time.",
            "One stone; all negative; a tie.",
            "a memoized minimax with heavy guidance.",
            "the difference DP with hints.",
            "the DP unaided with the space reduction.",
        ),
    },
    {
        "slug": "cb-candy",
        "title": "Fewest Candies by Rating",
        "text": "Children stand in a row, and ratings[i] is child i's rating. Give each child at least one candy, and give "
                "any child with a higher rating than a neighbor more candies than that neighbor. Return the fewest "
                "candies needed in total.",
        "signature": "candy(ratings: list of integers) -> integer",
        "constraints": ["1 <= ratings.length <= 2 * 10^4", "0 <= ratings[i] <= 2 * 10^4"],
        "examples": [
            {"input": {"ratings": [1, 3, 2, 2, 1]},
             "explanation": "Candies 1, 2, 1, 2, 1: equal neighbors need nothing special, for 7 in total."},
            {"input": {"ratings": [4, 4, 4]}, "explanation": "All equal, so one candy each."},
        ],
        "compare": "exact",
        "solve": """
            def solve(ratings):
                n = len(ratings)
                candies = [1] * n
                for i in range(1, n):
                    if ratings[i] > ratings[i - 1]:
                        candies[i] = candies[i - 1] + 1
                for i in range(n - 2, -1, -1):
                    if ratings[i] > ratings[i + 1]:
                        candies[i] = max(candies[i], candies[i + 1] + 1)
                return sum(candies)
        """,
        "brute": """
            def solve(ratings):
                candies = [1] * len(ratings)
                changed = True
                while changed:
                    changed = False
                    for i in range(len(ratings)):
                        for j in (i - 1, i + 1):
                            if 0 <= j < len(ratings) and ratings[i] > ratings[j] and candies[i] <= candies[j]:
                                candies[i] = candies[j] + 1
                                changed = True
                return sum(candies)
        """,
        "random_input": """
            def random_input(rng):
                return {'ratings': [rng.randint(0, 4) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-candy", "Fewest Candies by Rating",
            "Can the candidate satisfy both neighbor constraints with two greedy passes, left to right and right to "
            "left.",
            ["**Left pass** gives each child one more than the left neighbor when rated higher.",
             "**Right pass** raises children rated above their right neighbor, keeping the max of both passes.",
             "**Explains why two passes suffice.**",
             "**States O(n) time** (O(1)-space slope counting is a stretch)."],
            "one pass only; treats equal ratings as needing more; gives fixed amounts by rank.",
            "the two-pass solution, correct.",
            "two passes with the argument, and the O(1)-space slope method mentioned.",
            "Repeatedly fix violations until none remain: O(n^2).",
            "Two greedy passes. O(n) time, O(n) space.",
            "All equal; strictly increasing; strictly decreasing; a peak in the middle.",
            "the idea with hints.",
            "two passes with a hint.",
            "two passes unaided with the argument.",
        ),
    },
]
