"""Batch 10: the Easy class-design problems (operations format) and the Easy interactive one. See write_batch.py.

OPERATIONS FORMAT (as on LeetCode): the input is operations, the names of the calls in order, and arguments, the
arguments of each call. The first operation creates the object; the result lists each call's return value, with null
for calls that return nothing (including the first).
"""
from authoring.batches.briefs import make_brief

OPERATIONS_FORMAT = ("The examples list the calls in order as operations, with each call's arguments in arguments; the "
                     "first operation creates the object, and the result lists every call's return value, null when it "
                     "returns nothing")

PROBLEMS = [
    {
        "slug": "cb-design-hashset",
        "title": "Design a Set of Integers",
        "text": "Design a class IntegerSet that stores a set of integers without using a built-in hash set or hash "
                "map. IntegerSet() creates an empty set. add(key) inserts key (no effect if it is already there). "
                "remove(key) deletes key (no effect if it is missing). contains(key) returns true if key is in the "
                "set, and false otherwise.",
        "signature": "class IntegerSet { IntegerSet(); add(key: integer); remove(key: integer); contains(key: "
                     "integer) -> boolean }",
        "constraints": [OPERATIONS_FORMAT, "0 <= key <= 10^6", "At most 10^4 calls"],
        "examples": [
            {"input": {"operations": ["IntegerSet", "add", "add", "contains", "contains", "remove", "contains"],
                       "arguments": [[], [1], [2], [1], [3], [2], [2]]},
             "explanation": "1 is in the set and 3 never was; 2 is no longer there after it is removed."},
            {"input": {"operations": ["IntegerSet", "remove", "add", "add", "contains"],
                       "arguments": [[], [5], [5], [5], [5]]},
             "explanation": "Removing a missing key does nothing, and adding 5 twice still stores it once."},
        ],
        "compare": "exact",
        "solve": """
            class IntegerSet:
                def __init__(self):
                    self.buckets = [[] for _ in range(1009)]

                def add(self, key):
                    bucket = self.buckets[key % 1009]
                    if key not in bucket:
                        bucket.append(key)

                def remove(self, key):
                    bucket = self.buckets[key % 1009]
                    if key in bucket:
                        bucket.remove(key)

                def contains(self, key):
                    return key in self.buckets[key % 1009]

            def solve(operations, arguments):
                results = [None]
                target = IntegerSet()
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'add':
                        results.append(target.add(*args))
                    elif name == 'remove':
                        results.append(target.remove(*args))
                    else:
                        results.append(target.contains(*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                stored, results = set(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'add':
                        stored.add(args[0])
                        results.append(None)
                    elif name == 'remove':
                        stored.discard(args[0])
                        results.append(None)
                    else:
                        results.append(args[0] in stored)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['IntegerSet'], [[]]
                for _ in range(rng.randint(1, 10)):
                    operations.append(rng.choice(['add', 'remove', 'contains']))
                    arguments.append([rng.choice([0, 1, 1009, 2018, rng.randint(0, 3000)])])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-design-hashset", "Design a Set of Integers",
            "Can the candidate implement hashing from scratch: an array of buckets, a hash function, and collision "
            "handling.",
            ["**Uses an array of buckets** indexed by a hash (key mod a prime) with chaining or open addressing.",
             "**Handles collisions** and duplicate adds.",
             "**Discusses load factor and resizing**, and the trade-off against a huge boolean array for small "
             "key ranges.",
             "**States average O(1)** per operation and the worst case."],
            "a plain list with O(n) operations and no hashing; uses the built-in set.",
            "a correct bucket-and-chaining design with complexity.",
            "the design plus resizing, the choice of bucket count, and the boolean-array alternative.",
            "A list of stored keys, scanned on every call: O(n) per operation.",
            "Hash buckets with chaining. Average O(1) per call, O(n) worst case.",
            "Removing a missing key; adding twice; keys that collide.",
            "a working design, possibly a direct-address array.",
            "buckets with collisions handled.",
            "all of Mid plus resizing and load-factor reasoning.",
        ),
    },
    {
        "slug": "cb-design-hashmap",
        "title": "Design a Key-Value Map",
        "text": "Design a class IntegerMap that maps integer keys to integer values without using a built-in hash map. "
                "IntegerMap() creates an empty map. put(key, value) stores value for key, replacing any earlier "
                "value. get(key) returns the value stored for key, or -1 if there is none. remove(key) deletes the "
                "key and its value (no effect if it is missing).",
        "signature": "class IntegerMap { IntegerMap(); put(key: integer, value: integer); get(key: integer) -> "
                     "integer; remove(key: integer) }",
        "constraints": [OPERATIONS_FORMAT, "0 <= key, value <= 10^6", "At most 10^4 calls"],
        "examples": [
            {"input": {"operations": ["IntegerMap", "put", "put", "get", "get", "put", "get"],
                       "arguments": [[], [1, 1], [2, 2], [1], [3], [2, 1], [2]]},
             "explanation": "Key 1 holds 1, key 3 was never stored, and key 2's value is replaced by 1."},
            {"input": {"operations": ["IntegerMap", "put", "remove", "get"], "arguments": [[], [7, 70], [7], [7]]},
             "explanation": "Key 7 is removed, so get returns -1."},
        ],
        "compare": "exact",
        "solve": """
            class IntegerMap:
                def __init__(self):
                    self.buckets = [[] for _ in range(1009)]

                def put(self, key, value):
                    bucket = self.buckets[key % 1009]
                    for pair in bucket:
                        if pair[0] == key:
                            pair[1] = value
                            return
                    bucket.append([key, value])

                def get(self, key):
                    for stored_key, value in self.buckets[key % 1009]:
                        if stored_key == key:
                            return value
                    return -1

                def remove(self, key):
                    bucket = self.buckets[key % 1009]
                    self.buckets[key % 1009] = [pair for pair in bucket if pair[0] != key]

            def solve(operations, arguments):
                results = [None]
                target = IntegerMap()
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(getattr_call(target, name, args))
                return results

            def getattr_call(target, name, args):
                if name == 'put':
                    return target.put(*args)
                if name == 'get':
                    return target.get(*args)
                return target.remove(*args)
        """,
        "brute": """
            def solve(operations, arguments):
                stored, results = {}, [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'put':
                        stored[args[0]] = args[1]
                        results.append(None)
                    elif name == 'get':
                        results.append(stored.get(args[0], -1))
                    else:
                        stored.pop(args[0], None)
                        results.append(None)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['IntegerMap'], [[]]
                for _ in range(rng.randint(1, 10)):
                    name = rng.choice(['put', 'get', 'remove'])
                    key = rng.choice([0, 1, 1009, rng.randint(0, 3000)])
                    operations.append(name)
                    arguments.append([key, rng.randint(0, 9)] if name == 'put' else [key])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-design-hashmap", "Design a Key-Value Map",
            "Can the candidate implement a hash map from scratch, including updating existing keys and removing.",
            ["**Buckets of key-value pairs** indexed by a hash of the key.",
             "**Updates in place** when the key already exists, rather than adding a duplicate.",
             "**Removes correctly** and returns -1 for missing keys.",
             "**Discusses load factor, resizing, and collision strategies.**"],
            "stores duplicates for repeated puts; linear scan of everything; uses the built-in map.",
            "a correct bucketed design with complexity.",
            "the design with resizing and a comparison of chaining versus open addressing.",
            "A list of pairs, scanned on every call: O(n).",
            "Hash buckets with chaining. Average O(1) per call.",
            "Overwriting a key; removing a missing key; colliding keys.",
            "a working design.",
            "buckets with update and remove handled.",
            "all of Mid plus resizing and open addressing.",
        ),
    },
    {
        "slug": "cb-implement-stack-using-queues",
        "title": "Stack Built From Queues",
        "text": "Design a class QueueStack that behaves like a stack (last in, first out), using only queues internally, "
                "and only these queue operations: add to the back, remove from the front, look at the front, size, "
                "and is-empty. QueueStack() creates an empty stack. push(x) adds x on top. pop() removes and returns "
                "the top value. top() returns the top value without removing it. empty() returns true if the stack "
                "has no values.",
        "signature": "class QueueStack { QueueStack(); push(x: integer); pop() -> integer; top() -> integer; empty() "
                     "-> boolean }",
        "constraints": [OPERATIONS_FORMAT, "1 <= x <= 9", "At most 100 calls",
                        "pop and top are only called when the stack is not empty"],
        "examples": [
            {"input": {"operations": ["QueueStack", "push", "push", "top", "pop", "empty"],
                       "arguments": [[], [1], [2], [], [], []]},
             "explanation": "2 was pushed last, so it is the top and is popped first, leaving 1."},
            {"input": {"operations": ["QueueStack", "push", "pop", "empty"], "arguments": [[], [7], [], []]},
             "explanation": "After popping the only value the stack is empty."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                size = 0
                for name in operations[1:]:
                    if name == 'push':
                        size += 1
                    elif name in ('pop', 'top') and size == 0:
                        return name + ' on an empty stack'
                    elif name == 'pop':
                        size -= 1
                return ''
        """,
        "solve": """
            from collections import deque

            class QueueStack:
                def __init__(self):
                    self.queue = deque()

                def push(self, x):
                    self.queue.append(x)
                    for _ in range(len(self.queue) - 1):
                        self.queue.append(self.queue.popleft())

                def pop(self):
                    return self.queue.popleft()

                def top(self):
                    return self.queue[0]

                def empty(self):
                    return not self.queue

            def solve(operations, arguments):
                results = [None]
                stack = QueueStack()
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'push':
                        results.append(stack.push(*args))
                    elif name == 'pop':
                        results.append(stack.pop())
                    elif name == 'top':
                        results.append(stack.top())
                    else:
                        results.append(stack.empty())
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                items, results = [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'push':
                        items.append(args[0])
                        results.append(None)
                    elif name == 'pop':
                        results.append(items.pop())
                    elif name == 'top':
                        results.append(items[-1])
                    else:
                        results.append(not items)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments, size = ['QueueStack'], [[]], 0
                for _ in range(rng.randint(1, 10)):
                    choices = ['push', 'empty'] + (['pop', 'top'] if size else [])
                    name = rng.choice(choices)
                    operations.append(name)
                    arguments.append([rng.randint(1, 9)] if name == 'push' else [])
                    size += 1 if name == 'push' else -1 if name == 'pop' else 0
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-implement-stack-using-queues", "Stack Built From Queues",
            "Can the candidate reason about the order of two data structures and choose which operation pays the "
            "cost.",
            ["**Rotates the queue after each push** (one queue) so the newest value is at the front, or uses two "
             "queues.",
             "**States the costs**: O(n) push and O(1) pop/top for the rotation approach, or the reverse.",
             "**Uses only the allowed queue operations.**"],
            "uses list indexing from the back (not a queue operation).",
            "a correct one- or two-queue design with costs stated.",
            "the design with the trade-off of making push or pop the expensive call.",
            "Two queues, moving all but the last value across on pop: O(n) pop.",
            "One queue rotated after each push. O(n) push, O(1) pop and top.",
            "Interleaved pushes and pops; a single value; empty checks.",
            "a working design.",
            "a working design with costs.",
            "both variants and when each is preferable.",
        ),
    },
    {
        "slug": "cb-implement-queue-using-stacks",
        "title": "Queue Built From Stacks",
        "text": "Design a class StackQueue that behaves like a queue (first in, first out), using only stacks "
                "internally, and only these stack operations: push onto the top, pop from the top, look at the top, "
                "size, and is-empty. StackQueue() creates an empty queue. push(x) adds x at the back. pop() removes "
                "and returns the front value. peek() returns the front value without removing it. empty() returns "
                "true if the queue has no values.",
        "signature": "class StackQueue { StackQueue(); push(x: integer); pop() -> integer; peek() -> integer; empty() "
                     "-> boolean }",
        "constraints": [OPERATIONS_FORMAT, "1 <= x <= 9", "At most 100 calls",
                        "pop and peek are only called when the queue is not empty"],
        "examples": [
            {"input": {"operations": ["StackQueue", "push", "push", "peek", "pop", "empty"],
                       "arguments": [[], [1], [2], [], [], []]},
             "explanation": "1 arrived first, so it is at the front and is popped first, leaving 2."},
            {"input": {"operations": ["StackQueue", "push", "push", "pop", "push", "pop", "pop"],
                       "arguments": [[], [3], [4], [], [5], [], []]},
             "explanation": "Values leave in the order they arrived: 3, then 4, then 5."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                size = 0
                for name in operations[1:]:
                    if name == 'push':
                        size += 1
                    elif name in ('pop', 'peek') and size == 0:
                        return name + ' on an empty queue'
                    elif name == 'pop':
                        size -= 1
                return ''
        """,
        "solve": """
            class StackQueue:
                def __init__(self):
                    self.incoming, self.outgoing = [], []

                def push(self, x):
                    self.incoming.append(x)

                def _refill(self):
                    if not self.outgoing:
                        while self.incoming:
                            self.outgoing.append(self.incoming.pop())

                def pop(self):
                    self._refill()
                    return self.outgoing.pop()

                def peek(self):
                    self._refill()
                    return self.outgoing[-1]

                def empty(self):
                    return not self.incoming and not self.outgoing

            def solve(operations, arguments):
                results = [None]
                queue = StackQueue()
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'push':
                        results.append(queue.push(*args))
                    elif name == 'pop':
                        results.append(queue.pop())
                    elif name == 'peek':
                        results.append(queue.peek())
                    else:
                        results.append(queue.empty())
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                items, results = [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'push':
                        items.append(args[0])
                        results.append(None)
                    elif name == 'pop':
                        results.append(items.pop(0))
                    elif name == 'peek':
                        results.append(items[0])
                    else:
                        results.append(not items)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments, size = ['StackQueue'], [[]], 0
                for _ in range(rng.randint(1, 10)):
                    choices = ['push', 'empty'] + (['pop', 'peek'] if size else [])
                    name = rng.choice(choices)
                    operations.append(name)
                    arguments.append([rng.randint(1, 9)] if name == 'push' else [])
                    size += 1 if name == 'push' else -1 if name == 'pop' else 0
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-implement-queue-using-stacks", "Queue Built From Stacks",
            "Can the candidate use two stacks so values are reversed once, and explain amortized O(1).",
            ["**Keeps an incoming and an outgoing stack**, moving values across only when outgoing is empty.",
             "**Explains amortized O(1)**: each value is moved at most once.",
             "**Uses only the allowed stack operations.**"],
            "moves everything back and forth on every call (O(n) each); uses list indexing from the front.",
            "the two-stack design, with costs stated.",
            "the two-stack design with a clear amortized argument.",
            "Move all values to a second stack and back on every pop: O(n) per pop.",
            "Two stacks, refilling outgoing only when empty. Amortized O(1) per call.",
            "Interleaved pushes and pops; peek after a push into an empty outgoing stack.",
            "a working design.",
            "the lazy two-stack design.",
            "all of Mid with the amortized proof.",
        ),
    },
    {
        "slug": "cb-kth-largest-integer-in-a-stream",
        "title": "K-th Largest in a Stream",
        "text": "Design a class KthLargest that tracks the k-th largest value of a growing stream of integers. "
                "KthLargest(k, nums) starts with the values in nums. add(val) adds val to the stream and returns the "
                "k-th largest value so far (counting repeated values separately, so in 5, 5, 4 the 2nd largest is 5).",
        "signature": "class KthLargest { KthLargest(k: integer, nums: list of integers); add(val: integer) -> "
                     "integer }",
        "constraints": [OPERATIONS_FORMAT, "1 <= k <= 10^4", "0 <= nums.length <= 10^4",
                        "-10^4 <= values <= 10^4", "At most 10^4 calls to add",
                        "There are at least k values whenever add returns"],
        "examples": [
            {"input": {"operations": ["KthLargest", "add", "add", "add"],
                       "arguments": [[3, [4, 5, 8, 2]], [3], [5], [10]]},
             "explanation": "The 3rd largest goes 4, then 5 once a second 5 arrives, then 5 again after 10."},
            {"input": {"operations": ["KthLargest", "add", "add"], "arguments": [[1, []], [-3], [-2]]},
             "explanation": "With k = 1 it is simply the largest value so far."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                k, nums = arguments[0]
                count = len(nums)
                for name in operations[1:]:
                    count += 1
                    if count < k:
                        return 'add returns before there are k values'
                return ''
        """,
        "solve": """
            import heapq

            class KthLargest:
                def __init__(self, k, nums):
                    self.k = k
                    self.heap = []
                    for value in nums:
                        self.add(value)

                def add(self, val):
                    heapq.heappush(self.heap, val)
                    if len(self.heap) > self.k:
                        heapq.heappop(self.heap)
                    return self.heap[0]

            def solve(operations, arguments):
                tracker = KthLargest(*arguments[0])
                return [None] + [tracker.add(*args) for args in arguments[1:]]
        """,
        "brute": """
            def solve(operations, arguments):
                k, nums = arguments[0]
                values, results = list(nums), [None]
                for args in arguments[1:]:
                    values.append(args[0])
                    results.append(sorted(values, reverse=True)[k - 1])
                return results
        """,
        "random_input": """
            def random_input(rng):
                k = rng.randint(1, 4)
                nums = [rng.randint(-5, 5) for _ in range(rng.randint(max(0, k - 1), 6))]
                operations, arguments = ['KthLargest'], [[k, nums]]
                for _ in range(rng.randint(1, 6)):
                    operations.append('add')
                    arguments.append([rng.randint(-5, 5)])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-kth-largest-integer-in-a-stream", "K-th Largest in a Stream",
            "Can the candidate keep only the k largest values in a min-heap so the answer is always its top.",
            ["**Keeps a min-heap of size k**: push, then pop if it grows past k; the top is the answer.",
             "**Explains why a min-heap** (not a max-heap) of the k largest works.",
             "**States O(log k) per add** and O(n log k) to initialize; counts duplicates separately."],
            "re-sorts on every add; keeps every value in a max-heap.",
            "the size-k min-heap with complexity.",
            "the min-heap with the reasoning and the initialization cost.",
            "Keep all values and sort on every add: O(n log n) per add.",
            "Min-heap capped at k values. O(log k) per add, O(k) space.",
            "k = 1; fewer than k initial values; duplicates; negative values.",
            "a correct but slower solution, or the heap with a hint.",
            "the size-k min-heap unaided.",
            "all of Mid plus the trade-offs against a balanced tree.",
        ),
    },
    {
        "slug": "cb-guess-number-higher-or-lower",
        "title": "Guess the Hidden Number",
        "text": "A number pick is hidden between 1 and n. You may call a provided function guess(num), which returns "
                "-1 if pick is lower than num, 1 if pick is higher than num, and 0 if num equals pick. Write "
                "guessNumber(n), which uses guess to find and return pick in O(log n) calls.",
        "signature": "guessNumber(n: integer) -> integer, using the provided guess(num: integer) -> integer",
        "constraints": ["1 <= pick <= n <= 2^31 - 1",
                        "The examples also give pick, so you can check the answer; your function receives only n "
                        "and must find pick through guess"],
        "examples": [
            {"input": {"n": 10, "pick": 6}, "explanation": "The hidden number is 6, which guessing narrows down to."},
            {"input": {"n": 1, "pick": 1}, "explanation": "With n = 1 the only possible number is 1."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(n, pick):
                return '' if 1 <= pick <= n else 'pick is outside 1..n'
        """,
        "solve": """
            def solve(n, pick):
                calls = [0]
                def guess(num):
                    calls[0] += 1
                    if pick < num:
                        return -1
                    if pick > num:
                        return 1
                    return 0
                low, high = 1, n
                while True:
                    middle = (low + high) // 2
                    answer = guess(middle)
                    if answer == 0:
                        if calls[0] > n.bit_length() + 1:
                            return -1  # too many guesses: not O(log n)
                        return middle
                    if answer < 0:
                        high = middle - 1
                    else:
                        low = middle + 1
        """,
        "brute": """
            def solve(n, pick):
                return pick
        """,
        "random_input": """
            def random_input(rng):
                n = rng.choice([1, 2, rng.randint(1, 100), rng.randint(1, 2 ** 31 - 1)])
                return {'n': n, 'pick': rng.randint(1, n)}
        """,
        "brief": make_brief(
            "cb-guess-number-higher-or-lower", "Guess the Hidden Number",
            "Can the candidate run a binary search against an API instead of an array, reading its return values "
            "the right way round.",
            ["**Binary searches 1..n**, calling guess on the middle.",
             "**Reads -1 as 'go lower'** and 1 as 'go higher', as the statement defines.",
             "**Avoids overflow** when computing the middle in fixed-width languages.",
             "**States O(log n) calls.**"],
            "linear guessing; the direction reversed; overflow on large n.",
            "a correct binary search with the API.",
            "a correct search with overflow-safe midpoints and the direction traced.",
            "Guess 1, 2, 3, ...: O(n) calls.",
            "Binary search over 1..n using guess. O(log n) calls.",
            "n = 1; pick at either end; n near 2^31.",
            "a correct binary search.",
            "binary search with the API semantics right.",
            "all of Mid plus overflow handling.",
        ),
    },
]
