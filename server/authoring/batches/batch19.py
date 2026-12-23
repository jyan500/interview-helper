"""Batch 19: ten Medium problems whose answers come in any order or have several correct forms (unordered and
validate modes). See write_batch.py for the shape."""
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

RANDOM_BST = """
    def random_bst(rng, count):
        values = rng.sample(range(1, 30), count)
        tree = None
        def insert(node, value):
            if node is None:
                return [value, None, None]
            side = 1 if value < node[0] else 2
            node[side] = insert(node[side], value)
            return node
        for value in values:
            tree = insert(tree, value)
        return tree, values
"""

TREE_DIAGRAM = """
    def diagram(root, **others):
        return draw_tree(root)
"""

TREE_FORMAT = "The examples write a tree in level order, with null for a missing child"

PROBLEMS = [
    {
        "slug": "cb-top-k-elements-in-list",
        "title": "K Most Frequent Values",
        "text": "Given a list nums and an integer k, return the k values that appear most often, in any order. The input "
                "guarantees the answer is unique (no tie decides which values make the cut).",
        "signature": "topKFrequent(nums: list of integers, k: integer) -> list of integers",
        "constraints": ["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4",
                        "1 <= k <= number of distinct values", "The set of k most frequent values is unique"],
        "examples": [
            {"input": {"nums": [4, 4, 6, 6, 6, 7], "k": 2}, "explanation": "6 appears 3 times and 4 twice; 7 only once."},
            {"input": {"nums": [9], "k": 1}, "explanation": "9 is the only value."},
        ],
        "compare": "unordered",
        "check_input": """
            def check_input(nums, k):
                counts = {}
                for v in nums:
                    counts[v] = counts.get(v, 0) + 1
                ordered = sorted(counts.values(), reverse=True)
                if not 1 <= k <= len(ordered):
                    return 'k out of range'
                if k < len(ordered) and ordered[k - 1] == ordered[k]:
                    return 'a tie decides the answer'
                return ''
        """,
        "solve": """
            def solve(nums, k):
                counts = {}
                for value in nums:
                    counts[value] = counts.get(value, 0) + 1
                buckets = [[] for _ in range(len(nums) + 1)]
                for value, count in counts.items():
                    buckets[count].append(value)
                result = []
                for count in range(len(nums), 0, -1):
                    for value in buckets[count]:
                        result.append(value)
                        if len(result) == k:
                            return result
        """,
        "brute": """
            def solve(nums, k):
                distinct = sorted(set(nums), key=lambda v: -nums.count(v))
                return distinct[:k]
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    nums = [rng.randint(0, 4) for _ in range(rng.randint(1, 10))]
                    counts = {}
                    for v in nums:
                        counts[v] = counts.get(v, 0) + 1
                    ordered = sorted(counts.values(), reverse=True)
                    k = rng.randint(1, len(ordered))
                    if k == len(ordered) or ordered[k - 1] != ordered[k]:
                        return {'nums': nums, 'k': k}
        """,
        "brief": make_brief(
            "cb-top-k-elements-in-list", "K Most Frequent Values",
            "Can the candidate count with a hash map and select the top k in better than O(n log n), with buckets "
            "or a heap.",
            ["**Counts frequencies** with a hash map.",
             "**Selects the top k** with a size-k min-heap (O(n log k)) or frequency buckets (O(n)).",
             "**Explains bucket sort by frequency** (frequencies are at most n).",
             "**Compares with sorting all values by count.**"],
            "sorts the list without counting; returns the k largest values instead of most frequent.",
            "a correct hash map plus heap or sort.",
            "bucket sort by frequency in O(n), with the heap as an alternative.",
            "Count, then sort distinct values by count: O(n log n).",
            "Count, then bucket by frequency. O(n).",
            "k equal to the number of distinct values; one value; negative values.",
            "a correct count-and-sort.",
            "the heap or buckets unaided.",
            "buckets in O(n) with the trade-offs.",
        ),
    },
    {
        "slug": "cb-majority-element-ii",
        "title": "Values Appearing Over a Third",
        "text": "Given a list nums of length n, return every value that appears more than n / 3 times, in any order. Try "
                "to use O(1) extra memory.",
        "signature": "majorityThird(nums: list of integers) -> list of integers",
        "constraints": ["1 <= nums.length <= 5 * 10^4", "-10^9 <= nums[i] <= 10^9"],
        "examples": [
            {"input": {"nums": [1, 1, 2, 2, 3]},
             "explanation": "1 and 2 each appear twice, which is more than 5 / 3; 3 appears once."},
            {"input": {"nums": [1, 2, 3]}, "explanation": "Each value appears once, not more than 3 / 3."},
        ],
        "compare": "unordered",
        "solve": """
            def solve(nums):
                first = second = None
                count1 = count2 = 0
                for value in nums:
                    if value == first:
                        count1 += 1
                    elif value == second:
                        count2 += 1
                    elif count1 == 0:
                        first, count1 = value, 1
                    elif count2 == 0:
                        second, count2 = value, 1
                    else:
                        count1 -= 1
                        count2 -= 1
                return [c for c in {first, second} if c is not None and nums.count(c) * 3 > len(nums)]
        """,
        "brute": """
            def solve(nums):
                return [v for v in set(nums) if nums.count(v) * 3 > len(nums)]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 3) for _ in range(rng.randint(1, 10))]}
        """,
        "brief": make_brief(
            "cb-majority-element-ii", "Values Appearing Over a Third",
            "Can the candidate extend Boyer-Moore voting to two candidates and verify them with a second pass.",
            ["**Notes at most two values** can exceed n / 3.",
             "**Runs voting with two candidates and two counters.**",
             "**Verifies candidates with a second pass** (voting only finds possibilities).",
             "**States O(n) time, O(1) space.**"],
            "returns voting candidates without verifying; single-candidate voting.",
            "a hash-map count, correct.",
            "two-candidate voting with verification and the 'at most two' argument.",
            "Count every value with a hash map: O(n) space.",
            "Two-candidate Boyer-Moore voting, then a verification pass. O(n) time, O(1) space.",
            "No qualifying value; one qualifying value; all equal.",
            "a hash-map count.",
            "voting with a hint.",
            "voting unaided with the argument.",
        ),
    },
    {
        "slug": "cb-rotate-array",
        "title": "Rotate a List",
        "text": "Given a list nums and a non-negative integer k, rotate the list to the right by k steps in place (each "
                "step moves the last value to the front), using O(1) extra memory, and return it.",
        "signature": "rotate(nums: list of integers, k: integer) -> list of integers",
        "constraints": ["1 <= nums.length <= 10^5", "-2^31 <= nums[i] <= 2^31 - 1", "0 <= k <= 10^5"],
        "examples": [
            {"input": {"nums": [1, 2, 3, 4], "k": 1}, "explanation": "One step moves 4 to the front."},
            {"input": {"nums": [5, 6], "k": 3}, "explanation": "Three steps on two values act like one step."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, k):
                n = len(nums)
                k %= n
                def reverse(i, j):
                    while i < j:
                        nums[i], nums[j] = nums[j], nums[i]
                        i += 1
                        j -= 1
                reverse(0, n - 1)
                reverse(0, k - 1)
                reverse(k, n - 1)
                return nums
        """,
        "brute": """
            def solve(nums, k):
                for _ in range(k):
                    nums = [nums[-1]] + nums[:-1]
                return nums
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-9, 9) for _ in range(rng.randint(1, 7))], 'k': rng.randint(0, 10)}
        """,
        "brief": make_brief(
            "cb-rotate-array", "Rotate a List",
            "Can the candidate rotate in place with O(1) memory, using the three-reversal trick or cycle replacement.",
            ["**Reduces k modulo n.**",
             "**Three reversals**: reverse all, reverse the first k, reverse the rest.",
             "**Or cyclic replacements**, handling cycles when gcd(n, k) > 1.",
             "**States O(n) time, O(1) space.**"],
            "moves one step k times (O(n x k)); forgets k modulo n.",
            "an extra-array solution, or the reversal trick.",
            "the reversal trick with a reason it works, plus the k mod n case.",
            "Rotate one step at a time: O(n x k).",
            "Three reversals. O(n) time, O(1) space.",
            "k = 0; k a multiple of n; k larger than n.",
            "an extra-array rotation.",
            "the reversal trick unaided.",
            "all of Mid plus cyclic replacement.",
        ),
    },
    {
        "slug": "cb-generate-parentheses",
        "title": "All Balanced Bracket Strings",
        "text": "Given n, return every string made of n '(' and n ')' that is balanced (every '(' closed by a later ')', "
                "and no ')' without an earlier '(' to close). Return them in any order.",
        "signature": "generateParenthesis(n: integer) -> list of strings",
        "constraints": ["1 <= n <= 8"],
        "examples": [
            {"input": {"n": 2}, "explanation": "(()) and ()() are the only balanced strings with two pairs."},
            {"input": {"n": 1}, "explanation": "() is the only one."},
        ],
        "compare": "unordered",
        "solve": """
            def solve(n):
                result = []
                def build(text, opened, closed):
                    if len(text) == 2 * n:
                        result.append(text)
                        return
                    if opened < n:
                        build(text + '(', opened + 1, closed)
                    if closed < opened:
                        build(text + ')', opened, closed + 1)
                build('', 0, 0)
                return result
        """,
        "brute": """
            from itertools import product

            def solve(n):
                found = []
                for chars in product('()', repeat=2 * n):
                    depth = 0
                    for c in chars:
                        depth += 1 if c == '(' else -1
                        if depth < 0:
                            break
                    if depth == 0 and all(True for _ in chars):
                        balance, ok = 0, True
                        for c in chars:
                            balance += 1 if c == '(' else -1
                            if balance < 0:
                                ok = False
                        if ok and balance == 0:
                            found.append(''.join(chars))
                return found
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(1, 6)}
        """,
        "brief": make_brief(
            "cb-generate-parentheses", "All Balanced Bracket Strings",
            "Can the candidate generate only valid strings with backtracking, using the open and close counts to "
            "prune.",
            ["**Adds '(' while fewer than n are open**, and ')' only while closes < opens.",
             "**Never generates invalid strings**, so no filtering is needed.",
             "**Knows the count is the Catalan number** and the complexity roughly O(4^n / sqrt n)."],
            "generates all 2^(2n) strings and filters without improvement; produces unbalanced strings.",
            "correct pruned backtracking.",
            "pruned backtracking with the Catalan-number complexity discussion.",
            "Generate every string of n of each bracket and keep the balanced ones: O(2^(2n) x n).",
            "Backtracking with open/close counts. O(Catalan(n) x n).",
            "n = 1; the count for n = 3 (5) as a sanity check.",
            "a correct backtracking solution with help.",
            "pruned backtracking unaided.",
            "all of Mid with the complexity argument.",
        ),
    },
    {
        "slug": "cb-reorder-linked-list",
        "title": "Reorder a Linked List",
        "text": "Given the head of a linked list L0, L1, ..., Ln, reorder its nodes in place to L0, Ln, L1, Ln-1, L2, "
                "Ln-2, ...: alternately one from the front and one from the back. Change the links, not the values, and "
                "return the head.",
        "signature": "reorderList(head: head node of a linked list) -> head node of the list",
        "constraints": ["The examples write a linked list as its values from head to tail",
                        "The list has between 1 and 5 * 10^4 nodes", "1 <= node value <= 1000"],
        "examples": [
            {"input": {"head": [10, 20, 30, 40, 50, 60]},
             "explanation": "Front and back alternate: 10, 60, 20, 50, 30, 40."},
            {"input": {"head": [7]}, "explanation": "A single node stays as it is."},
        ],
        "compare": "exact",
        "solve": """
            def solve(head):
                # find the middle, reverse the second half, then weave the halves (on a list of values)
                n = len(head)
                first, second = head[:(n + 1) // 2], head[(n + 1) // 2:][::-1]
                result = []
                for i in range(len(first)):
                    result.append(first[i])
                    if i < len(second):
                        result.append(second[i])
                return result
        """,
        "brute": """
            def solve(head):
                values, result = list(head), []
                take_front = True
                while values:
                    result.append(values.pop(0) if take_front else values.pop())
                    take_front = not take_front
                return result
        """,
        "random_input": """
            def random_input(rng):
                return {'head': [rng.randint(1, 9) for _ in range(rng.randint(1, 8))]}
        """,
        "brief": make_brief(
            "cb-reorder-linked-list", "Reorder a Linked List",
            "Can the candidate combine three linked-list techniques in place: find the middle with slow and fast "
            "pointers, reverse the second half, and merge alternately.",
            ["**Finds the middle** with slow and fast pointers.",
             "**Reverses the second half** in place.",
             "**Weaves the two halves**, ending the list correctly (no cycle left behind).",
             "**States O(n) time, O(1) space**, versus O(n) space with an array or stack."],
            "copies values into an array and rewrites them, ignoring 'change the links'; leaves a cycle.",
            "a correct array- or stack-based solution, or the in-place one with bugs fixed.",
            "the three-step in-place solution, traced on odd and even lengths.",
            "Store the nodes in an array and relink from both ends: O(n) space.",
            "Middle, reverse, merge. O(n) time, O(1) space.",
            "One or two nodes; odd and even lengths.",
            "an array-based solution.",
            "the in-place three steps with hints.",
            "the in-place solution unaided.",
        ),
    },
    {
        "slug": "cb-insert-into-a-binary-search-tree",
        "title": "Insert Into a Search Tree",
        "text": "Given the root of a binary search tree (every node's left subtree holds smaller values and its right "
                "subtree larger ones) and a value val not already in it, insert val as a new leaf where a search for "
                "val would end: start at the root and go left when val is smaller, right when larger, until the child "
                "you need is missing. Return the root.",
        "signature": "insertIntoBST(root: root node of a binary search tree, val: integer) -> root node of the tree",
        "constraints": [TREE_FORMAT + ", and the result the same way without trailing nulls",
                        "The tree has between 0 and 10^4 nodes", "All values are different, and val is not in the tree"],
        "examples": [
            {"input": {"root": [8, 3, 10], "val": 4},
             "explanation": "4 is smaller than 8 and larger than 3, so it becomes 3's right child."},
            {"input": {"root": [], "val": 5}, "explanation": "The tree was empty, so 5 becomes the root."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(root, val):
                return '' if val not in root else 'val is already in the tree'
        """,
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0],
        "solve": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root, val):
                tree = build(root)
                if tree is None:
                    return [val]
                node = tree
                while True:
                    side = 1 if val < node[0] else 2
                    if node[side] is None:
                        node[side] = [val, None, None]
                        return serialize(tree)
                    node = node[side]
        """),
        "brute": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root, val):
                def insert(node):
                    if node is None:
                        return [val, None, None]
                    if val < node[0]:
                        return [node[0], insert(node[1]), node[2]]
                    return [node[0], node[1], insert(node[2])]
                return serialize(insert(build(root)))
        """),
        "random_input": joined(RANDOM_BST, SERIALIZE_TREE, """
            def random_input(rng):
                tree, values = random_bst(rng, rng.randint(0, 7)) if rng.random() < 0.9 else (None, [])
                val = rng.choice([v for v in range(1, 31) if v not in values])
                return {'root': serialize(tree), 'val': val}
        """),
        "brief": make_brief(
            "cb-insert-into-a-binary-search-tree", "Insert Into a Search Tree",
            "Can the candidate walk down a BST and attach a new leaf at the right spot.",
            ["**Walks down comparing with each node** until the needed child is missing.",
             "**Attaches the new node there** and returns the original root (or the new node for an empty tree).",
             "**States O(h) time**, O(1) space iteratively."],
            "rebuilds the tree; inserts at the root and breaks the ordering.",
            "a correct recursive or iterative insert.",
            "the iterative insert with the empty-tree case.",
            "Collect all values, add val, rebuild a tree: O(n log n).",
            "Walk down and attach a leaf. O(h) time.",
            "Empty tree; val smaller or larger than everything; a skewed tree.",
            "a correct insert.",
            "the iterative insert unaided.",
            "all of Mid quickly, plus balancing concerns.",
        ),
    },
    {
        "slug": "cb-delete-node-in-a-bst",
        "title": "Delete From a Search Tree",
        "text": "Given the root of a binary search tree (every node's left subtree holds smaller values and its right "
                "subtree larger ones) and a key, delete the node holding key if there is one, and return the root of "
                "the result. Any binary search tree holding exactly the remaining values is accepted. If key isn't in "
                "the tree, return it unchanged.",
        "signature": "deleteNode(root: root node of a binary search tree, key: integer) -> root node of the tree",
        "constraints": [TREE_FORMAT + ", and the result the same way without trailing nulls",
                        "The tree has between 0 and 10^4 nodes", "All values are different"],
        "examples": [
            {"input": {"root": [8, 3, 10, 1, 6], "key": 3},
             "explanation": "3 is removed; here 6 takes its place, but any valid search tree of the remaining values "
                            "is accepted."},
            {"input": {"root": [2, 1], "key": 5}, "explanation": "5 isn't in the tree, so it is returned unchanged."},
        ],
        "compare": "validate",
        "validate": joined(BUILD_TREE, """
            def validate(answer, root, key):
                if not isinstance(answer, list):
                    return 'not a level-order list'
                expected = sorted(v for v in root if v is not None and v != key)
                tree = build(answer)
                values, stack = [], [(tree, None, None)]
                while stack:
                    node, low, high = stack.pop()
                    if node is None:
                        continue
                    if (low is not None and node[0] <= low) or (high is not None and node[0] >= high):
                        return 'not a binary search tree'
                    values.append(node[0])
                    stack += [(node[1], low, node[0]), (node[2], node[0], high)]
                if answer and answer[-1] is None:
                    return 'trailing null'
                return '' if sorted(values) == expected else 'the tree does not hold exactly the remaining values'
        """),
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0],
        "solve": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root, key):
                def delete(node):
                    if node is None:
                        return None
                    if key < node[0]:
                        node[1] = delete_from(node[1], key)
                    elif key > node[0]:
                        node[2] = delete_from(node[2], key)
                    else:
                        if node[1] is None:
                            return node[2]
                        if node[2] is None:
                            return node[1]
                        successor = node[2]
                        while successor[1] is not None:
                            successor = successor[1]
                        node[0] = successor[0]
                        node[2] = delete_from(node[2], successor[0])
                    return node
                def delete_from(node, value):
                    nonlocal key
                    saved, key = key, value
                    result = delete(node)
                    key = saved
                    return result
                return serialize(delete(build(root)))
        """),
        "brute": joined(SERIALIZE_TREE, """
            def solve(root, key):
                # rebuild a search tree from the remaining values, inserting them in their original level order
                tree = None
                def insert(node, value):
                    if node is None:
                        return [value, None, None]
                    side = 1 if value < node[0] else 2
                    node[side] = insert(node[side], value)
                    return node
                for value in root:
                    if value is not None and value != key:
                        tree = insert(tree, value)
                return serialize(tree)
        """),
        "random_input": joined(RANDOM_BST, SERIALIZE_TREE, """
            def random_input(rng):
                tree, values = random_bst(rng, rng.randint(1, 8))
                key = rng.choice(values) if rng.random() < 0.8 else 99
                return {'root': serialize(tree), 'key': key}
        """),
        "brief": make_brief(
            "cb-delete-node-in-a-bst", "Delete From a Search Tree",
            "Can the candidate handle the three deletion cases (no child, one child, two children) and keep the BST "
            "ordering.",
            ["**Finds the node** by walking down.",
             "**No or one child**: replace the node with its child (or nothing).",
             "**Two children**: replace its value with the in-order successor (or predecessor) and delete that node "
             "from the right subtree.",
             "**States O(h) time.**"],
            "deletes the node and drops its subtrees; breaks the ordering with the two-children case.",
            "a correct recursive delete covering all three cases.",
            "all three cases explained and traced, including deleting the root.",
            "Collect the remaining values and rebuild a search tree: O(n log n).",
            "Recursive delete with the successor replacement. O(h) time.",
            "Key not present; deleting the root; deleting a leaf; a node with two children.",
            "a correct delete with help on the two-children case.",
            "all three cases unaided.",
            "all of Mid plus iterative deletion.",
        ),
    },
    {
        "slug": "cb-k-closest-points-to-origin",
        "title": "K Points Closest to the Origin",
        "text": "Given a list of points [x, y] and an integer k, return the k points closest to the origin (0, 0) by "
                "straight-line distance, in any order. The input guarantees the answer is unique.",
        "signature": "kClosestPoints(points: list of pairs of integers, k: integer) -> list of pairs of integers",
        "constraints": ["1 <= k <= points.length <= 10^4", "-10^4 <= x, y <= 10^4",
                        "The set of k closest points is unique"],
        "examples": [
            {"input": {"points": [[3, 3], [5, -1], [-2, 4]], "k": 2},
             "explanation": "Squared distances are 18, 26 and 20, so (3, 3) and (-2, 4) are closest."},
            {"input": {"points": [[0, 1]], "k": 1}, "explanation": "There is only one point."},
        ],
        "compare": "unordered",
        "check_input": """
            def check_input(points, k):
                distances = sorted(x * x + y * y for x, y in points)
                if k < len(distances) and distances[k - 1] == distances[k]:
                    return 'a tie decides the answer'
                return ''
        """,
        "solve": """
            import heapq

            def solve(points, k):
                heap = []
                for x, y in points:
                    heapq.heappush(heap, (-(x * x + y * y), x, y))
                    if len(heap) > k:
                        heapq.heappop(heap)
                return [[x, y] for _, x, y in heap]
        """,
        "brute": """
            def solve(points, k):
                return sorted(points, key=lambda p: p[0] * p[0] + p[1] * p[1])[:k]
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    points = [[rng.randint(-5, 5), rng.randint(-5, 5)] for _ in range(rng.randint(1, 6))]
                    k = rng.randint(1, len(points))
                    distances = sorted(x * x + y * y for x, y in points)
                    if k == len(distances) or distances[k - 1] != distances[k]:
                        return {'points': points, 'k': k}
        """,
        "brief": make_brief(
            "cb-k-closest-points-to-origin", "K Points Closest to the Origin",
            "Can the candidate pick the k smallest by distance with a heap or quickselect, using squared distances.",
            ["**Compares squared distances** (no square roots needed).",
             "**Size-k max-heap**: O(n log k); or quickselect: average O(n).",
             "**States the trade-offs** and that any order is fine."],
            "sorts by x or y only; takes square roots and compares floats carelessly.",
            "sort by squared distance, or a heap.",
            "a heap or quickselect with the trade-offs explained.",
            "Sort all points by squared distance: O(n log n).",
            "Size-k max-heap (O(n log k)) or quickselect (average O(n)).",
            "k = n; points on the axes; negative coordinates.",
            "a correct sort-based solution.",
            "the heap solution unaided.",
            "quickselect with the worst-case discussion.",
        ),
    },
    {
        "slug": "cb-reorganize-string",
        "title": "Rearrange So No Neighbors Match",
        "text": "Given a string s, rearrange its letters so that no two neighboring letters are the same, and return any "
                "such arrangement. Return an empty string if it's impossible.",
        "signature": "reorganizeString(s: string) -> string",
        "constraints": ["1 <= s.length <= 500", "s contains only lowercase English letters"],
        "examples": [
            {"input": {"s": "aab"}, "explanation": "aba keeps the two a's apart; any valid arrangement is accepted."},
            {"input": {"s": "aaab"}, "explanation": "Three a's can't be kept apart with only one other letter."},
        ],
        "compare": "validate",
        "validate": """
            def validate(answer, s):
                if not isinstance(answer, str):
                    return 'not a string'
                counts = {}
                for c in s:
                    counts[c] = counts.get(c, 0) + 1
                possible = max(counts.values()) <= (len(s) + 1) // 2
                if answer == '':
                    return '' if not possible else 'an arrangement exists but none was returned'
                if sorted(answer) != sorted(s):
                    return 'not a rearrangement of s'
                if any(a == b for a, b in zip(answer, answer[1:])):
                    return 'two neighboring letters match'
                return ''
        """,
        "solve": """
            import heapq

            def solve(s):
                counts = {}
                for c in s:
                    counts[c] = counts.get(c, 0) + 1
                heap = [(-count, c) for c, count in counts.items()]
                heapq.heapify(heap)
                result, held = [], None
                while heap:
                    count, c = heapq.heappop(heap)
                    result.append(c)
                    if held:
                        heapq.heappush(heap, held)
                    held = (count + 1, c) if count + 1 < 0 else None
                if held:
                    return ''
                return ''.join(result)
        """,
        "brute": """
            from itertools import permutations

            def solve(s):
                for arrangement in permutations(s):
                    if all(a != b for a, b in zip(arrangement, arrangement[1:])):
                        return ''.join(arrangement)
                return ''
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('aab') for _ in range(rng.randint(1, 7)))}
        """,
        "brief": make_brief(
            "cb-reorganize-string", "Rearrange So No Neighbors Match",
            "Can the candidate place the most frequent letters first while keeping equal letters apart, and know "
            "when it's impossible.",
            ["**Impossible exactly when** some letter appears more than (n + 1) / 2 times.",
             "**Greedy with a max-heap**: take the most frequent letter that differs from the last one placed.",
             "**Or fills even positions first** with the most frequent letter, then the rest.",
             "**States O(n log k)** with the heap (k distinct letters)."],
            "sorts and hopes; tries all permutations; misses the impossibility condition.",
            "a correct heap greedy with the impossible case.",
            "the greedy with the (n + 1) / 2 bound explained, or the even-positions method.",
            "Try permutations until one works: factorial.",
            "Max-heap greedy holding back the last letter used. O(n log k).",
            "A single letter; impossible counts; all distinct letters.",
            "a correct greedy with help.",
            "the heap greedy unaided.",
            "all of Mid plus the even-index fill and the general k-distance variant.",
        ),
    },
    {
        "slug": "cb-longest-happy-string",
        "title": "Longest String Without Triple Letters",
        "text": "Given counts a, b and c, build the longest possible string using at most a letters 'a', b letters 'b' "
                "and c letters 'c', with no letter appearing three times in a row (no \"aaa\", \"bbb\" or \"ccc\"). "
                "Return any longest such string; it may be empty.",
        "signature": "longestDiverseString(a: integer, b: integer, c: integer) -> string",
        "constraints": ["0 <= a, b, c <= 100", "a + b + c > 0"],
        "examples": [
            {"input": {"a": 2, "b": 2, "c": 1},
             "explanation": "All five letters fit, since none needs to appear three times in a row; any arrangement "
                            "like that is accepted."},
            {"input": {"a": 0, "b": 0, "c": 5}, "explanation": "Only two c's can sit together, so the answer is cc."},
        ],
        "compare": "validate",
        "validate": """
            def validate(answer, a, b, c):
                if not isinstance(answer, str) or any(ch not in 'abc' for ch in answer):
                    return 'not a string of a, b and c'
                if answer.count('a') > a or answer.count('b') > b or answer.count('c') > c:
                    return 'uses too many of a letter'
                if 'aaa' in answer or 'bbb' in answer or 'ccc' in answer:
                    return 'a letter appears three times in a row'
                # the longest possible length, by search over (counts left, last letter, run length)
                best = {}
                def longest(left, last, run):
                    key = (left, last, run)
                    if key in best:
                        return best[key]
                    result = 0
                    for i, letter in enumerate('abc'):
                        if left[i] and not (letter == last and run == 2):
                            remaining = tuple(n - (j == i) for j, n in enumerate(left))
                            result = max(result, 1 + longest(remaining, letter, run + 1 if letter == last else 1))
                    best[key] = result
                    return result
                target = longest((a, b, c), '', 0)
                return '' if len(answer) == target else 'shorter than the longest possible (%d)' % target
        """,
        "solve": """
            import heapq

            def solve(a, b, c):
                heap = [(-count, letter) for count, letter in ((a, 'a'), (b, 'b'), (c, 'c')) if count]
                heapq.heapify(heap)
                result = []
                while heap:
                    count, letter = heapq.heappop(heap)
                    if len(result) >= 2 and result[-1] == result[-2] == letter:
                        if not heap:
                            break
                        count2, letter2 = heapq.heappop(heap)
                        result.append(letter2)
                        if count2 + 1:
                            heapq.heappush(heap, (count2 + 1, letter2))
                        heapq.heappush(heap, (count, letter))
                    else:
                        result.append(letter)
                        if count + 1:
                            heapq.heappush(heap, (count + 1, letter))
                return ''.join(result)
        """,
        "brute": """
            def solve(a, b, c):
                best = {}
                def build(left, last, run):
                    key = (left, last, run)
                    if key in best:
                        return best[key]
                    result = ''
                    for i, letter in enumerate('abc'):
                        if left[i] and not (letter == last and run == 2):
                            remaining = tuple(n - (j == i) for j, n in enumerate(left))
                            candidate = letter + build(remaining, letter, run + 1 if letter == last else 1)
                            if len(candidate) > len(result):
                                result = candidate
                    best[key] = result
                    return result
                return build((a, b, c), '', 0)
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    a, b, c = rng.randint(0, 6), rng.randint(0, 6), rng.randint(0, 6)
                    if a + b + c:
                        return {'a': a, 'b': b, 'c': c}
        """,
        "brief": make_brief(
            "cb-longest-happy-string", "Longest String Without Triple Letters",
            "Can the candidate run a greedy with a max-heap that places the most plentiful letter unless it would "
            "make a triple, in which case it places the next one.",
            ["**Max-heap by remaining count.**",
             "**Places the top letter** unless the last two letters are already that letter; then places the "
             "second letter instead, or stops if there is none.",
             "**Explains why the greedy gives the longest string.**",
             "**States O(a + b + c) time** (the heap has at most 3 entries)."],
            "places letters round-robin; stops too early; produces triples.",
            "a correct heap greedy.",
            "the greedy with an argument for why it is longest and edge cases traced.",
            "Search over (counts left, last letter, run length) for the longest string.",
            "Max-heap greedy that skips a letter about to triple. O(a + b + c).",
            "Only one letter available (at most two); balanced counts (use everything); two letters zero.",
            "a correct greedy with help.",
            "the heap greedy unaided.",
            "all of Mid with the justification.",
        ),
    },
]
