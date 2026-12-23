"""Batch 22: the remaining Medium class-design problems (operations format, see batch10.py) and Maximum Frequency Stack
(Hard). See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

OPERATIONS_FORMAT = ("The examples list the calls in order as operations, with each call's arguments in arguments; the "
                     "first operation creates the object, and the result lists every call's return value, null when it "
                     "returns nothing")


def run_calls(class_name):
    """The usual driver: create the object from the first call's arguments, then call each method by name. Spelled out
    per class (no getattr, which the sandbox refuses)."""
    return class_name


PROBLEMS = [
    {
        "slug": "cb-copy-linked-list-with-random-pointer",
        "title": "Copy a List With Random Links",
        "text": "Each node of a linked list has a value, a next link, and a random link that points to any node in the "
                "list or to nothing. Return a deep copy: a new list of new nodes with the same values, where each new "
                "node's next and random links point to the corresponding new nodes, never to the original ones.",
        "signature": "copyRandomList(head: head node of the list) -> head node of the copy",
        "constraints": ["The examples write the list as [value, random index] pairs from head to tail, where random "
                        "index is the position of the node the random link points to, or null; the result is written "
                        "the same way",
                        "The list has between 0 and 1000 nodes", "-10^4 <= node value <= 10^4"],
        "examples": [
            {"input": {"head": [[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]},
             "explanation": "The copy has the same values and the same shape of random links, made of new nodes."},
            {"input": {"head": [[3, 0]]}, "explanation": "A single node whose random link points to itself."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(head):
                return '' if all(r is None or 0 <= r < len(head) for _, r in head) else 'random index out of range'
        """,
        "solve": """
            def solve(head):
                # build real nodes as [value, next, random], copy with a map from old node to new, then write it back
                nodes = [[value, None, None] for value, _ in head]
                for i, (value, random_index) in enumerate(head):
                    nodes[i][1] = nodes[i + 1] if i + 1 < len(nodes) else None
                    nodes[i][2] = nodes[random_index] if random_index is not None else None
                copies = {}
                node = nodes[0] if nodes else None
                while node is not None:
                    copies[id(node)] = [node[0], None, None]
                    node = node[1]
                node = nodes[0] if nodes else None
                while node is not None:
                    copy = copies[id(node)]
                    copy[1] = copies[id(node[1])] if node[1] is not None else None
                    copy[2] = copies[id(node[2])] if node[2] is not None else None
                    node = node[1]
                order, node = [], copies[id(nodes[0])] if nodes else None
                while node is not None:
                    order.append(node)
                    node = node[1]
                position = {id(n): i for i, n in enumerate(order)}
                return [[n[0], position[id(n[2])] if n[2] is not None else None] for n in order]
        """,
        "brute": """
            def solve(head):
                return [list(pair) for pair in head]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(0, 6)
                return {'head': [[rng.randint(-9, 9), rng.choice([None] + list(range(n)))] for _ in range(n)]}
        """,
        "brief": make_brief(
            "cb-copy-linked-list-with-random-pointer", "Copy a List With Random Links",
            "Can the candidate deep-copy a structure with arbitrary cross links, mapping old nodes to new ones "
            "(a hash map, or interleaving copies into the list).",
            ["**Maps each original node to its copy** in a first pass, then wires next and random links in a "
             "second.",
             "**Or interleaves copies** (A, A', B, B', ...) to set random links without a map, then separates the "
             "lists, for O(1) extra space.",
             "**Never links a copy to an original node.**",
             "**States O(n) time.**"],
            "copies values only, pointing random links at original nodes; a single pass that hits uncreated nodes.",
            "the two-pass hash-map copy.",
            "the hash map plus the interleaving O(1)-space method.",
            "For each node, find its random target's position by scanning: O(n^2).",
            "Hash map from original to copy, two passes. O(n) time, O(n) space; interleaving for O(1) extra.",
            "Empty list; random pointing to itself; random null everywhere.",
            "the hash-map copy with help.",
            "the two-pass copy unaided.",
            "the interleaving method unaided.",
        ),
    },
    {
        "slug": "cb-design-circular-queue",
        "title": "Design a Circular Queue",
        "text": "Design a fixed-size queue class CircularQueue. CircularQueue(k) creates an empty queue holding at most k "
                "values. enQueue(value) adds value at the back and returns true, or returns false if the queue is full. "
                "deQueue() removes the front value and returns true, or returns false if the queue is empty. Front() "
                "and Rear() return the front and back values, or -1 if the queue is empty. isEmpty() and isFull() "
                "return booleans.",
        "signature": "class CircularQueue { CircularQueue(k: integer); enQueue(value: integer) -> boolean; deQueue() "
                     "-> boolean; Front() -> integer; Rear() -> integer; isEmpty() -> boolean; isFull() -> boolean }",
        "constraints": [OPERATIONS_FORMAT, "1 <= k <= 1000", "0 <= value <= 1000", "At most 3000 calls"],
        "examples": [
            {"input": {"operations": ["CircularQueue", "enQueue", "enQueue", "enQueue", "Rear", "isFull", "deQueue",
                                      "enQueue", "Front"],
                       "arguments": [[2], [1], [2], [3], [], [], [], [4], []]},
             "explanation": "With room for 2, adding 3 fails; after removing 1, adding 4 succeeds and 2 is at the front."},
            {"input": {"operations": ["CircularQueue", "deQueue", "Front", "isEmpty"], "arguments": [[1], [], [], []]},
             "explanation": "An empty queue can't remove anything and has no front."},
        ],
        "compare": "exact",
        "solve": """
            class CircularQueue:
                def __init__(self, k):
                    self.slots, self.head, self.count = [0] * k, 0, 0

                def enQueue(self, value):
                    if self.count == len(self.slots):
                        return False
                    self.slots[(self.head + self.count) % len(self.slots)] = value
                    self.count += 1
                    return True

                def deQueue(self):
                    if self.count == 0:
                        return False
                    self.head = (self.head + 1) % len(self.slots)
                    self.count -= 1
                    return True

                def Front(self):
                    return self.slots[self.head] if self.count else -1

                def Rear(self):
                    return self.slots[(self.head + self.count - 1) % len(self.slots)] if self.count else -1

                def isEmpty(self):
                    return self.count == 0

                def isFull(self):
                    return self.count == len(self.slots)

            def solve(operations, arguments):
                queue, results = CircularQueue(*arguments[0]), [None]
                calls = {'enQueue': queue.enQueue, 'deQueue': queue.deQueue, 'Front': queue.Front,
                         'Rear': queue.Rear, 'isEmpty': queue.isEmpty, 'isFull': queue.isFull}
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(calls[name](*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                k, items, results = arguments[0][0], [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'enQueue':
                        ok = len(items) < k
                        if ok:
                            items.append(args[0])
                        results.append(ok)
                    elif name == 'deQueue':
                        ok = bool(items)
                        if ok:
                            items.pop(0)
                        results.append(ok)
                    elif name == 'Front':
                        results.append(items[0] if items else -1)
                    elif name == 'Rear':
                        results.append(items[-1] if items else -1)
                    elif name == 'isEmpty':
                        results.append(not items)
                    else:
                        results.append(len(items) == k)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['CircularQueue'], [[rng.randint(1, 3)]]
                for _ in range(rng.randint(1, 10)):
                    name = rng.choice(['enQueue', 'enQueue', 'deQueue', 'Front', 'Rear', 'isEmpty', 'isFull'])
                    operations.append(name)
                    arguments.append([rng.randint(0, 9)] if name == 'enQueue' else [])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-design-circular-queue", "Design a Circular Queue",
            "Can the candidate implement a ring buffer with a head index and a count, wrapping with modulo.",
            ["**Fixed array plus head index and count** (or head and tail with one slot kept empty).",
             "**Computes the tail as (head + count) % k** and wraps on dequeue.",
             "**Distinguishes empty from full** cleanly.",
             "**O(1) per operation.**"],
            "shifts elements on dequeue; can't tell full from empty with only head and tail.",
            "a correct ring buffer.",
            "a ring buffer with the full/empty distinction explained.",
            "A list with pop from the front: O(n) dequeue.",
            "Ring buffer with head and count. O(1) per operation.",
            "k = 1; filling and emptying repeatedly so the indices wrap; operations on an empty queue.",
            "a working design, maybe with shifting.",
            "the ring buffer unaided.",
            "all of Mid plus thread-safety considerations.",
        ),
    },
    {
        "slug": "cb-lru-cache",
        "title": "Least Recently Used Cache",
        "text": "Design a class LRUCache with a fixed capacity. LRUCache(capacity) creates an empty cache. get(key) returns "
                "the value for key, or -1 if it isn't stored. put(key, value) stores or updates the value; if this "
                "makes the cache hold more than capacity keys, it removes the least recently used key. Both get and put "
                "count as using a key. Both operations must take O(1) average time.",
        "signature": "class LRUCache { LRUCache(capacity: integer); get(key: integer) -> integer; put(key: integer, "
                     "value: integer) }",
        "constraints": [OPERATIONS_FORMAT, "1 <= capacity <= 3000", "0 <= key <= 10^4", "0 <= value <= 10^5",
                        "At most 2 * 10^5 calls"],
        "examples": [
            {"input": {"operations": ["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"],
                       "arguments": [[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]]},
             "explanation": "Reading key 1 makes key 2 the least recent, so adding 3 removes 2; adding 4 then "
                            "removes 1."},
            {"input": {"operations": ["LRUCache", "put", "put", "get"], "arguments": [[1], [5, 50], [5, 55], [5]]},
             "explanation": "Updating key 5 replaces its value without removing anything."},
        ],
        "compare": "exact",
        "solve": """
            class LRUCache:
                def __init__(self, capacity):
                    self.capacity = capacity
                    self.nodes = {}
                    self.head = [None, None, None, None]  # [key, value, prev, next] sentinels
                    self.tail = [None, None, self.head, None]
                    self.head[3] = self.tail

                def _unlink(self, node):
                    node[2][3], node[3][2] = node[3], node[2]

                def _push_front(self, node):
                    node[2], node[3] = self.head, self.head[3]
                    self.head[3][2] = node
                    self.head[3] = node

                def get(self, key):
                    node = self.nodes.get(key)
                    if node is None:
                        return -1
                    self._unlink(node)
                    self._push_front(node)
                    return node[1]

                def put(self, key, value):
                    node = self.nodes.get(key)
                    if node is not None:
                        node[1] = value
                        self._unlink(node)
                    else:
                        node = [key, value, None, None]
                        self.nodes[key] = node
                    self._push_front(node)
                    if len(self.nodes) > self.capacity:
                        oldest = self.tail[2]
                        self._unlink(oldest)
                        del self.nodes[oldest[0]]

            def solve(operations, arguments):
                cache, results = LRUCache(*arguments[0]), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(cache.get(*args) if name == 'get' else cache.put(*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                capacity, order, values, results = arguments[0][0], [], {}, [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    key = args[0]
                    if name == 'get':
                        if key in values:
                            order.remove(key)
                            order.append(key)
                            results.append(values[key])
                        else:
                            results.append(-1)
                    else:
                        if key in values:
                            order.remove(key)
                        values[key] = args[1]
                        order.append(key)
                        if len(order) > capacity:
                            del values[order.pop(0)]
                        results.append(None)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['LRUCache'], [[rng.randint(1, 3)]]
                for _ in range(rng.randint(1, 10)):
                    if rng.random() < 0.5:
                        operations.append('put')
                        arguments.append([rng.randint(0, 4), rng.randint(0, 9)])
                    else:
                        operations.append('get')
                        arguments.append([rng.randint(0, 4)])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-lru-cache", "Least Recently Used Cache",
            "Can the candidate combine a hash map with a doubly linked list so lookups, recency updates and "
            "evictions are all O(1).",
            ["**Hash map from key to list node** for O(1) lookup.",
             "**Doubly linked list in recency order**, with sentinel head and tail to avoid edge cases.",
             "**Moves a node to the front on get and put**, evicts from the back.",
             "**Knows the built-in ordered map shortcut** and can still implement the list."],
            "a list scanned for recency (O(n)); forgets that get updates recency; evicts the wrong key.",
            "a correct map plus doubly linked list.",
            "the design with sentinels, every operation traced, and the ordered-map shortcut discussed.",
            "A list of keys in recency order, removing and appending on each use: O(n).",
            "Hash map + doubly linked list. O(1) per operation.",
            "Capacity 1; updating an existing key; getting a missing key; repeated gets.",
            "a working design with help on the list.",
            "the map plus list unaided.",
            "all of Mid plus concurrency or TTL follow-ups.",
        ),
    },
    {
        "slug": "cb-construct-quad-tree",
        "title": "Build a Quad Tree",
        "text": "grid is an n by n grid of 0s and 1s, where n is a power of 2. Build its quad tree: if every cell of a "
                "square region has the same value, that region is a leaf holding the value; otherwise it is split into "
                "four equal quarters, each built the same way. Write a leaf as its value (0 or 1) and a split region as "
                "a list of its four quarters in the order top-left, top-right, bottom-left, bottom-right. Return the "
                "tree for the whole grid.",
        "signature": "construct(grid: list of lists of integers) -> quad tree (0, 1, or a list of four quad trees)",
        "constraints": ["n is 1, 2, 4, 8, 16, 32 or 64", "grid[r][c] is 0 or 1"],
        "examples": [
            {"input": {"grid": [[1, 1, 0, 0], [1, 1, 0, 0], [1, 1, 1, 0], [1, 1, 0, 1]]},
             "explanation": "The top-left quarter is all 1s and the top-right all 0s; the bottom-left is all 1s, and "
                            "the bottom-right is mixed, so it splits into single cells."},
            {"input": {"grid": [[0]]}, "explanation": "A single cell is one leaf."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(grid):
                n = len(grid)
                if n & (n - 1) or any(len(row) != n for row in grid):
                    return 'grid is not n by n with n a power of 2'
                return ''
        """,
        "diagram": """
            def diagram(grid):
                return draw_grid(grid)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(grid):
                n = len(grid)
                prefix = [[0] * (n + 1) for _ in range(n + 1)]
                for r in range(n):
                    for c in range(n):
                        prefix[r + 1][c + 1] = grid[r][c] + prefix[r][c + 1] + prefix[r + 1][c] - prefix[r][c]
                def build(r, c, size):
                    total = prefix[r + size][c + size] - prefix[r][c + size] - prefix[r + size][c] + prefix[r][c]
                    if total == 0:
                        return 0
                    if total == size * size:
                        return 1
                    half = size // 2
                    return [build(r, c, half), build(r, c + half, half), build(r + half, c, half),
                            build(r + half, c + half, half)]
                return build(0, 0, n)
        """,
        "brute": """
            def solve(grid):
                def build(cells):
                    values = {v for row in cells for v in row}
                    if len(values) == 1:
                        return values.pop()
                    half = len(cells) // 2
                    top, bottom = cells[:half], cells[half:]
                    return [build([row[:half] for row in top]), build([row[half:] for row in top]),
                            build([row[:half] for row in bottom]), build([row[half:] for row in bottom])]
                return build(grid)
        """,
        "random_input": """
            def random_input(rng):
                n = rng.choice((1, 2, 4))
                return {'grid': [[rng.choice((0, 1, 1)) for _ in range(n)] for _ in range(n)]}
        """,
        "brief": make_brief(
            "cb-construct-quad-tree", "Build a Quad Tree",
            "Can the candidate recurse on quarters, stopping at uniform regions, and check uniformity efficiently.",
            ["**Recurses on the four quarters** in the stated order.",
             "**Stops at a uniform region**, checked by scanning or with a 2-D prefix sum.",
             "**Or builds bottom-up**, merging four equal leaves into one.",
             "**States O(n^2 log n)** with scanning, O(n^2) with prefix sums or bottom-up merging."],
            "splits uniform regions anyway; wrong quarter order.",
            "a correct recursive build with scanning.",
            "the build with prefix sums or bottom-up merging, and the complexity explained.",
            "Recursively scan each region for uniformity: O(n^2 log n).",
            "Recursion with a 2-D prefix sum for O(1) uniformity checks. O(n^2).",
            "A uniform grid (a single leaf); 1 by 1; a checkerboard (fully split).",
            "a correct recursive build.",
            "the recursive build unaided.",
            "all of Mid with an O(n^2) uniformity check.",
        ),
    },
    {
        "slug": "cb-design-twitter-feed",
        "title": "Design a Simple Social Feed",
        "text": "Design a class Twitter. Twitter() starts empty. postTweet(userId, tweetId) posts a new tweet; every "
                "tweetId is unique, and later calls post newer tweets. getNewsFeed(userId) returns the ids of the 10 "
                "most recent tweets posted by the user or anyone they follow, newest first (fewer if there aren't 10). "
                "follow(followerId, followeeId) and unfollow(followerId, followeeId) start and stop following; "
                "following yourself or someone you already follow, or unfollowing someone you don't follow, changes "
                "nothing.",
        "signature": "class Twitter { Twitter(); postTweet(userId, tweetId: integers); getNewsFeed(userId: integer) -> "
                     "list of integers; follow(followerId, followeeId: integers); unfollow(followerId, followeeId: "
                     "integers) }",
        "constraints": [OPERATIONS_FORMAT, "1 <= userId, followerId, followeeId <= 500", "0 <= tweetId <= 10^4",
                        "At most 3 * 10^4 calls"],
        "examples": [
            {"input": {"operations": ["Twitter", "postTweet", "getNewsFeed", "follow", "postTweet", "getNewsFeed",
                                      "unfollow", "getNewsFeed"],
                       "arguments": [[], [1, 5], [1], [1, 2], [2, 6], [1], [1, 2], [1]]},
             "explanation": "After following user 2, user 1 sees tweet 6 above tweet 5; after unfollowing, only 5 "
                            "remains."},
            {"input": {"operations": ["Twitter", "getNewsFeed"], "arguments": [[], [3]]},
             "explanation": "A user with no tweets and no follows has an empty feed."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            class Twitter:
                def __init__(self):
                    self.time = 0
                    self.tweets = {}
                    self.following = {}

                def postTweet(self, userId, tweetId):
                    self.time += 1
                    self.tweets.setdefault(userId, []).append((self.time, tweetId))

                def getNewsFeed(self, userId):
                    people = self.following.get(userId, set()) | {userId}
                    recent = []
                    for person in people:
                        recent += self.tweets.get(person, [])[-10:]
                    return [tweet for _, tweet in heapq.nlargest(10, recent)]

                def follow(self, followerId, followeeId):
                    if followerId != followeeId:
                        self.following.setdefault(followerId, set()).add(followeeId)

                def unfollow(self, followerId, followeeId):
                    self.following.get(followerId, set()).discard(followeeId)

            def solve(operations, arguments):
                feed, results = Twitter(), [None]
                calls = {'postTweet': feed.postTweet, 'getNewsFeed': feed.getNewsFeed, 'follow': feed.follow,
                         'unfollow': feed.unfollow}
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(calls[name](*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                posts, follows, results = [], set(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'postTweet':
                        posts.append(tuple(args))
                        results.append(None)
                    elif name == 'follow':
                        if args[0] != args[1]:
                            follows.add(tuple(args))
                        results.append(None)
                    elif name == 'unfollow':
                        follows.discard(tuple(args))
                        results.append(None)
                    else:
                        user = args[0]
                        seen = [t for u, t in reversed(posts) if u == user or (user, u) in follows]
                        results.append(seen[:10])
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments, tweet = ['Twitter'], [[]], 0
                for _ in range(rng.randint(1, 16)):
                    name = rng.choice(['postTweet', 'postTweet', 'getNewsFeed', 'follow', 'unfollow'])
                    operations.append(name)
                    if name == 'postTweet':
                        tweet += 1
                        arguments.append([rng.randint(1, 3), tweet])
                    elif name == 'getNewsFeed':
                        arguments.append([rng.randint(1, 3)])
                    else:
                        arguments.append([rng.randint(1, 3), rng.randint(1, 3)])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-design-twitter-feed", "Design a Simple Social Feed",
            "Can the candidate store per-user timelines with timestamps and merge the most recent 10 across followed "
            "users with a heap.",
            ["**Stores each user's tweets with a global timestamp.**",
             "**Builds the feed by merging** the latest tweets of the user and followees with a heap (k-way merge), "
             "taking 10.",
             "**Handles self-follow and unfollow edge cases.**",
             "**Discusses complexity** (O(F log F) per feed for F followees) and fan-out-on-write alternatives."],
            "scans every tweet ever posted for each feed; includes unfollowed users; ignores self.",
            "a correct design with a heap or sorting.",
            "the k-way merge design plus the push/pull (fan-out) trade-off.",
            "Scan all tweets in reverse for each feed: O(total tweets).",
            "Per-user lists plus a heap merge of the recent tweets. O(F log F) per feed.",
            "Unfollowing someone not followed; following yourself; fewer than 10 tweets.",
            "a working design.",
            "the heap-merge design unaided.",
            "all of Mid plus scaling discussion.",
        ),
    },
    {
        "slug": "cb-implement-prefix-tree",
        "title": "Implement a Trie",
        "text": "Design a class Trie that stores words. Trie() creates an empty trie. insert(word) adds word. "
                "search(word) returns true if word was inserted exactly. startsWith(prefix) returns true if any "
                "inserted word starts with prefix.",
        "signature": "class Trie { Trie(); insert(word: string); search(word: string) -> boolean; startsWith(prefix: "
                     "string) -> boolean }",
        "constraints": [OPERATIONS_FORMAT, "1 <= word.length, prefix.length <= 2000",
                        "Words and prefixes contain only lowercase English letters", "At most 3 * 10^4 calls"],
        "examples": [
            {"input": {"operations": ["Trie", "insert", "search", "search", "startsWith", "insert", "search"],
                       "arguments": [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]]},
             "explanation": "app is a prefix of apple but not a word until it is inserted itself."},
            {"input": {"operations": ["Trie", "startsWith"], "arguments": [[], ["a"]]},
             "explanation": "Nothing has been inserted, so no word starts with a."},
        ],
        "compare": "exact",
        "solve": """
            class Trie:
                def __init__(self):
                    self.root = {}

                def insert(self, word):
                    node = self.root
                    for letter in word:
                        node = node.setdefault(letter, {})
                    node['$'] = True

                def _walk(self, text):
                    node = self.root
                    for letter in text:
                        node = node.get(letter)
                        if node is None:
                            return None
                    return node

                def search(self, word):
                    node = self._walk(word)
                    return node is not None and '$' in node

                def startsWith(self, prefix):
                    return self._walk(prefix) is not None

            def solve(operations, arguments):
                trie, results = Trie(), [None]
                calls = {'insert': trie.insert, 'search': trie.search, 'startsWith': trie.startsWith}
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(calls[name](*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                words, results = set(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'insert':
                        words.add(args[0])
                        results.append(None)
                    elif name == 'search':
                        results.append(args[0] in words)
                    else:
                        results.append(any(w.startswith(args[0]) for w in words))
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['Trie'], [[]]
                for _ in range(rng.randint(1, 10)):
                    operations.append(rng.choice(['insert', 'search', 'startsWith']))
                    arguments.append([''.join(rng.choice('ab') for _ in range(rng.randint(1, 3)))])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-implement-prefix-tree", "Implement a Trie",
            "Can the candidate implement a trie with child links per letter and an end-of-word marker.",
            ["**Nodes with children per letter** (array of 26 or a map) and an end-of-word flag.",
             "**search requires the end flag**; startsWith only requires the path to exist.",
             "**States O(L) per operation** and the memory trade-off of arrays versus maps."],
            "stores words in a list and scans; search returns true for prefixes.",
            "a correct trie.",
            "a trie with the array/map trade-off and a shared walk helper.",
            "A set of words, scanning for prefixes: O(total length) per startsWith.",
            "Trie with an end marker. O(L) per operation.",
            "A word that's a prefix of another; searching a prefix that isn't a word; empty trie.",
            "a working trie.",
            "a clean trie unaided.",
            "all of Mid plus delete or counting variants.",
        ),
    },
    {
        "slug": "cb-design-word-search-data-structure",
        "title": "Word Dictionary With Wildcards",
        "text": "Design a class WordDictionary. WordDictionary() starts empty. addWord(word) adds a word. search(word) "
                "returns true if some added word matches word, where each '.' in word matches any single letter.",
        "signature": "class WordDictionary { WordDictionary(); addWord(word: string); search(word: string) -> boolean }",
        "constraints": [OPERATIONS_FORMAT, "1 <= word.length <= 25",
                        "Added words contain lowercase letters; searched words contain lowercase letters and at most 2 "
                        "dots", "At most 10^4 calls"],
        "examples": [
            {"input": {"operations": ["WordDictionary", "addWord", "addWord", "search", "search", "search"],
                       "arguments": [[], ["bad"], ["mad"], ["pad"], [".ad"], ["b.."]]},
             "explanation": "pad wasn't added, but .ad matches bad and mad, and b.. matches bad."},
            {"input": {"operations": ["WordDictionary", "addWord", "search"], "arguments": [[], ["a"], ["a."]]},
             "explanation": "a. needs two letters, and the only word has one."},
        ],
        "compare": "exact",
        "solve": """
            class WordDictionary:
                def __init__(self):
                    self.root = {}

                def addWord(self, word):
                    node = self.root
                    for letter in word:
                        node = node.setdefault(letter, {})
                    node['$'] = True

                def search(self, word):
                    stack = [(self.root, 0)]
                    while stack:
                        node, i = stack.pop()
                        if i == len(word):
                            if '$' in node:
                                return True
                            continue
                        if word[i] == '.':
                            stack += [(child, i + 1) for key, child in node.items() if key != '$']
                        elif word[i] in node:
                            stack.append((node[word[i]], i + 1))
                    return False

            def solve(operations, arguments):
                dictionary, results = WordDictionary(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(dictionary.addWord(*args) if name == 'addWord' else dictionary.search(*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                words, results = [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'addWord':
                        words.append(args[0])
                        results.append(None)
                    else:
                        pattern = args[0]
                        results.append(any(len(w) == len(pattern) and all(p in ('.', c) for p, c in zip(pattern, w))
                                           for w in words))
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['WordDictionary'], [[]]
                for _ in range(rng.randint(1, 10)):
                    if rng.random() < 0.5:
                        operations.append('addWord')
                        arguments.append([''.join(rng.choice('ab') for _ in range(rng.randint(1, 3)))])
                    else:
                        word = list(''.join(rng.choice('ab') for _ in range(rng.randint(1, 3))))
                        for _ in range(rng.randint(0, 2)):
                            word[rng.randrange(len(word))] = '.'
                        operations.append('search')
                        arguments.append([''.join(word)])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-design-word-search-data-structure", "Word Dictionary With Wildcards",
            "Can the candidate extend a trie search to branch on '.' with DFS, and reason about the cost.",
            ["**Trie for added words** with end markers.",
             "**DFS on search**: follow the exact child for letters, try every child for '.'.",
             "**Requires the end marker** at the final position (length must match).",
             "**Discusses complexity**: O(L) without dots, up to O(26^d x L) with d dots."],
            "regex over every word; ignores word length; '.' matching zero letters.",
            "a correct trie with DFS for dots.",
            "the trie DFS with the cost of dots and an iterative version.",
            "Compare the pattern with every stored word: O(words x L).",
            "Trie plus DFS on wildcards. O(L) without dots.",
            "All dots; a pattern longer than any word; a word that's a prefix of another.",
            "a working dictionary, maybe by scanning.",
            "the trie DFS unaided.",
            "all of Mid with the complexity discussion.",
        ),
    },
    {
        "slug": "cb-clone-graph",
        "title": "Clone a Graph",
        "text": "Given a node of a connected undirected graph, return a deep copy of the whole graph: new nodes with the "
                "same values and the same connections, never reusing original nodes. Node values are 1 to n and each "
                "node's value is its label.",
        "signature": "cloneGraph(node: a node of the graph) -> the copy of that node",
        "constraints": ["The examples write the graph as an adjacency list: position i lists the neighbors of node "
                        "i + 1, and the given node is node 1 (an empty list means no graph); the result is written the "
                        "same way",
                        "0 <= n <= 100", "Edges are undirected, with no repeats and no self-loops",
                        "The graph is connected"],
        "examples": [
            {"input": {"adjacency": [[2, 4], [1, 3], [2, 4], [1, 3]]},
             "explanation": "The copy is a square of four new nodes linked the same way: 1-2, 2-3, 3-4 and 4-1."},
            {"input": {"adjacency": [[]]}, "explanation": "A single node with no neighbors."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(adjacency):
                n = len(adjacency)
                for i, neighbors in enumerate(adjacency, start=1):
                    for j in neighbors:
                        if not 1 <= j <= n or j == i or i not in adjacency[j - 1]:
                            return 'not a symmetric adjacency list'
                return ''
        """,
        "solve": """
            def solve(adjacency):
                if not adjacency:
                    return []
                # real nodes as [value, neighbor list], copied with a map from original to copy (BFS)
                originals = {i + 1: [i + 1, []] for i in range(len(adjacency))}
                for i, neighbors in enumerate(adjacency):
                    originals[i + 1][1] = [originals[j] for j in neighbors]
                copies = {id(originals[1]): [1, []]}
                queue = [originals[1]]
                for node in queue:
                    for neighbor in node[1]:
                        if id(neighbor) not in copies:
                            copies[id(neighbor)] = [neighbor[0], []]
                            queue.append(neighbor)
                        copies[id(node)][1].append(copies[id(neighbor)])
                by_value = {copy[0]: copy for copy in copies.values()}
                return [[n[0] for n in by_value[v][1]] for v in range(1, len(adjacency) + 1)]
        """,
        "brute": """
            def solve(adjacency):
                return [list(neighbors) for neighbors in adjacency]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(0, 6)
                edges = set()
                for i in range(2, n + 1):
                    edges.add((rng.randint(1, i - 1), i))
                for _ in range(rng.randint(0, 4)):
                    a, b = rng.randint(1, max(n, 1)), rng.randint(1, max(n, 1))
                    if a != b:
                        edges.add((min(a, b), max(a, b)))
                adjacency = [[] for _ in range(n)]
                for a, b in sorted(edges):
                    adjacency[a - 1].append(b)
                    adjacency[b - 1].append(a)
                return {'adjacency': adjacency}
        """,
        "brief": make_brief(
            "cb-clone-graph", "Clone a Graph",
            "Can the candidate deep-copy a graph with cycles, using a map from original to copy so each node is "
            "created once.",
            ["**Keeps a map from original node to its copy**, created on first visit.",
             "**BFS or DFS** over the graph, adding copied neighbors to each copy.",
             "**Handles cycles** (the map stops infinite recursion).",
             "**States O(V + E).**"],
            "creates duplicate copies of the same node; infinite recursion on cycles; reuses original nodes.",
            "a correct BFS or DFS clone with a map.",
            "the clone with cycle handling explained and both traversals compared.",
            "Rebuild the graph from its adjacency list by value.",
            "BFS or DFS with an original-to-copy map. O(V + E).",
            "Empty graph; a single node; cycles; a fully connected graph.",
            "a correct clone with help.",
            "the map-based clone unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-count-squares",
        "title": "Count Squares From Points",
        "text": "Design a class DetectSquares. DetectSquares() starts empty. add(point) stores a point [x, y]; duplicate "
                "points are allowed and count separately. count(point) returns the number of ways to choose three "
                "stored points that, together with the query point, form an axis-aligned square with positive area.",
        "signature": "class DetectSquares { DetectSquares(); add(point: pair of integers); count(point: pair of "
                     "integers) -> integer }",
        "constraints": [OPERATIONS_FORMAT, "0 <= x, y <= 1000", "At most 3000 calls"],
        "examples": [
            {"input": {"operations": ["DetectSquares", "add", "add", "add", "count", "add", "count"],
                       "arguments": [[], [[3, 10]], [[11, 2]], [[3, 2]], [[11, 10]], [[11, 2]], [[11, 10]]]},
             "explanation": "The points (3, 10), (11, 2) and (3, 2) complete one square with (11, 10); a second copy of "
                            "(11, 2) makes two ways."},
            {"input": {"operations": ["DetectSquares", "add", "count"], "arguments": [[], [[1, 1]], [[1, 1]]]},
             "explanation": "A square needs positive area, so a point can't pair with itself."},
        ],
        "compare": "exact",
        "solve": """
            class DetectSquares:
                def __init__(self):
                    self.counts = {}

                def add(self, point):
                    key = tuple(point)
                    self.counts[key] = self.counts.get(key, 0) + 1

                def count(self, point):
                    x, y = point
                    total = 0
                    for (px, py), times in self.counts.items():
                        if abs(px - x) == abs(py - y) and px != x:
                            total += times * self.counts.get((px, y), 0) * self.counts.get((x, py), 0)
                    return total

            def solve(operations, arguments):
                squares, results = DetectSquares(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(squares.add(*args) if name == 'add' else squares.count(*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                points, results = [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'add':
                        points.append(tuple(args[0]))
                        results.append(None)
                        continue
                    qx, qy = args[0]
                    total = 0
                    for i, (ax, ay) in enumerate(points):
                        for j, (bx, by) in enumerate(points):
                            for k, (cx, cy) in enumerate(points):
                                if len({i, j, k}) < 3:
                                    continue
                                # a is diagonal from the query, b shares the query's y, c shares the query's x
                                side = ax - qx
                                if side != 0 and abs(side) == abs(ay - qy) and (bx, by) == (ax, qy) and (cx, cy) == (qx, ay):
                                    total += 1
                    results.append(total)
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments = ['DetectSquares'], [[]]
                for _ in range(rng.randint(1, 8)):
                    operations.append(rng.choice(['add', 'add', 'count']))
                    arguments.append([[rng.randint(0, 2), rng.randint(0, 2)]])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-count-squares", "Count Squares From Points",
            "Can the candidate count squares by choosing the diagonal corner from stored points and multiplying the "
            "counts of the other two corners.",
            ["**Stores point counts** in a hash map.",
             "**For each stored point diagonal to the query** (same distance in x and y, non-zero), multiplies the "
             "counts of the two remaining corners.",
             "**Counts duplicates as separate ways.**",
             "**States O(distinct points) per count.**"],
            "checks only one orientation; counts zero-area squares; ignores duplicates.",
            "a correct diagonal-based count.",
            "the diagonal method with duplicate multiplication explained.",
            "Try every triple of stored points: O(n^3) per count.",
            "Hash map of counts; iterate diagonal candidates. O(distinct points) per count.",
            "Duplicate points; the query matching a stored point; squares in all four directions.",
            "a correct but slow count.",
            "the diagonal method unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-maximum-frequency-stack",
        "title": "Most Frequent Element Stack",
        "text": "Design a class FreqStack. FreqStack() starts empty. push(val) pushes val on top. pop() removes and returns "
                "the value that occurs most often in the stack; if several values are tied, it removes the one whose "
                "most recent copy is closest to the top.",
        "signature": "class FreqStack { FreqStack(); push(val: integer); pop() -> integer }",
        "constraints": [OPERATIONS_FORMAT, "0 <= val <= 10^9", "At most 2 * 10^4 calls",
                        "pop is only called when the stack is not empty"],
        "examples": [
            {"input": {"operations": ["FreqStack", "push", "push", "push", "push", "push", "push", "pop", "pop", "pop",
                                      "pop"],
                       "arguments": [[], [5], [7], [5], [7], [4], [5], [], [], [], []]},
             "explanation": "5 occurs three times and goes first; then 5 and 7 tie and 7 is nearer the top; then 5; "
                            "then 4, 7 tie at one and 4 is nearer the top."},
            {"input": {"operations": ["FreqStack", "push", "pop"], "arguments": [[], [9], []]},
             "explanation": "The only value is popped."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                size = 0
                for name in operations[1:]:
                    if name == 'push':
                        size += 1
                    else:
                        if size == 0:
                            return 'pop on an empty stack'
                        size -= 1
                return ''
        """,
        "solve": """
            class FreqStack:
                def __init__(self):
                    self.frequency = {}
                    self.groups = {}
                    self.top = 0

                def push(self, val):
                    f = self.frequency.get(val, 0) + 1
                    self.frequency[val] = f
                    self.groups.setdefault(f, []).append(val)
                    self.top = max(self.top, f)

                def pop(self):
                    val = self.groups[self.top].pop()
                    self.frequency[val] -= 1
                    if not self.groups[self.top]:
                        self.top -= 1
                    return val

            def solve(operations, arguments):
                stack, results = FreqStack(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    results.append(stack.push(*args) if name == 'push' else stack.pop())
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                items, results = [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'push':
                        items.append(args[0])
                        results.append(None)
                        continue
                    best = max(items.count(v) for v in items)
                    for i in range(len(items) - 1, -1, -1):
                        if items.count(items[i]) == best:
                            results.append(items.pop(i))
                            break
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments, size = ['FreqStack'], [[]], 0
                for _ in range(rng.randint(1, 12)):
                    name = rng.choice(['push', 'push'] + (['pop'] if size else []))
                    operations.append(name)
                    arguments.append([rng.randint(0, 3)] if name == 'push' else [])
                    size += 1 if name == 'push' else -1
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-maximum-frequency-stack", "Most Frequent Element Stack",
            "Can the candidate group pushes by frequency level (a stack per frequency) so the most frequent, most "
            "recent value is always on top of the highest group.",
            ["**Tracks each value's frequency** in a map.",
             "**Keeps a stack per frequency**: pushing a value onto group f when its frequency becomes f.",
             "**Pops from the highest non-empty group**, which handles the tie rule automatically.",
             "**O(1) per operation.**"],
            "a heap without a recency tie-break; scanning the stack on each pop.",
            "a correct heap with (frequency, push time) keys, O(log n).",
            "the stack-per-frequency design in O(1), with the tie rule explained.",
            "Scan the stack for the most frequent value on each pop: O(n).",
            "Frequency map plus a stack per frequency. O(1) per operation.",
            "All distinct values (behaves like a stack); one repeated value; ties.",
            "a working design with help.",
            "the heap design, or groups with a hint.",
            "the stack-per-frequency design unaided.",
        ),
    },
]
