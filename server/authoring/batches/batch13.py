"""Batch 13: ten Medium problems (trees, heaps and scheduling, backtracking). See write_batch.py for the shape."""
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

GROW_TREE = """
    def grow(rng, depth, low, high):
        if depth == 0 or rng.random() < 0.3:
            return None
        return [rng.randint(low, high), grow(rng, depth - 1, low, high), grow(rng, depth - 1, low, high)]
"""


def random_tree_input(extra="", low=-9, high=9, allow_empty=True):
    """random_input source for a single tree argument named root, plus `extra` lines adding more arguments to
    `arguments` (they may use `values`, the tree's level-order list)."""
    return joined(GROW_TREE, SERIALIZE_TREE, f"""
        def random_input(rng):
            tree = grow(rng, rng.randint(0, 5), {low}, {high})
            while tree is None and not {allow_empty}:
                tree = grow(rng, rng.randint(1, 5), {low}, {high})
            values = serialize(tree)
            arguments = {{'root': values}}
            {extra}
            return arguments
    """)


TREE_DIAGRAM = """
    def diagram(root, **others):
        return draw_tree(root)
"""

TREE_FORMAT = "The examples write a tree in level order, with null for a missing child"

PROBLEMS = [
    {
        "slug": "cb-binary-tree-right-side-view",
        "title": "Tree Seen From the Right",
        "text": "Given the root of a binary tree, imagine standing to its right. Return the values of the nodes you "
                "can see, from top to bottom: on each level, the rightmost node.",
        "signature": "rightSideView(root: root node of a binary tree) -> list of integers",
        "constraints": [TREE_FORMAT, "The tree has between 0 and 100 nodes", "-100 <= node value <= 100"],
        "examples": [
            {"input": {"root": [1, 2, 3, 4]},
             "explanation": "4 is the only node on the third level, so it is seen even though it is on the left."},
            {"input": {"root": [5, None, 6]}, "explanation": "Each level has one node: 5, then 6."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                tree = build(root)
                seen, level = [], [tree] if tree else []
                while level:
                    seen.append(level[-1][0])
                    level = [child for node in level for child in (node[1], node[2]) if child]
                return seen
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                first = {}
                def visit(node, depth):
                    if node is None:
                        return
                    if depth not in first:
                        first[depth] = node[0]
                    visit(node[2], depth + 1)
                    visit(node[1], depth + 1)
                visit(build(root), 0)
                return [first[d] for d in sorted(first)]
        """),
        "random_input": random_tree_input(),
        "brief": make_brief(
            "cb-binary-tree-right-side-view", "Tree Seen From the Right",
            "Can the candidate see that 'visible from the right' means the last node of each BFS level, including "
            "left-side nodes on deeper levels.",
            ["**Takes the last node of each BFS level.**",
             "**Or does a DFS visiting right before left**, recording the first node per depth.",
             "**Handles deeper left nodes** that are visible because nothing is to their right.",
             "**States O(n) time.**"],
            "only follows right children; misses left nodes on deeper levels.",
            "a correct BFS or DFS solution.",
            "both approaches with the left-node case explained.",
            "DFS right-first, keeping the first value per depth: O(n).",
            "BFS by level, taking the last node. O(n) time, O(w) space.",
            "Empty tree; a left-only chain; uneven depths.",
            "a correct level-order solution.",
            "BFS or DFS unaided with the left-node case.",
            "both approaches quickly.",
        ),
    },
    {
        "slug": "cb-count-good-nodes-in-binary-tree",
        "title": "Count Unbeaten Nodes",
        "text": "In a binary tree, a node is good if no node on the path from the root down to it (including the root) "
                "has a value greater than its own. Given the root, return the number of good nodes.",
        "signature": "goodNodes(root: root node of a binary tree) -> integer",
        "constraints": [TREE_FORMAT, "The tree has between 1 and 10^5 nodes", "-10^4 <= node value <= 10^4"],
        "examples": [
            {"input": {"root": [2, 1, 3, None, None, 2, 4]},
             "explanation": "2, 3 and 4 have nothing larger above them, while 1 and the lower 2 do."},
            {"input": {"root": [7]}, "explanation": "The root alone is always good."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                count, stack = 0, [(build(root), float('-inf'))]
                while stack:
                    node, highest = stack.pop()
                    if node is None:
                        continue
                    if node[0] >= highest:
                        count += 1
                    highest = max(highest, node[0])
                    stack += [(node[1], highest), (node[2], highest)]
                return count
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                good = []
                def visit(node, path):
                    if node is None:
                        return
                    good.append(all(v <= node[0] for v in path))
                    visit(node[1], path + [node[0]])
                    visit(node[2], path + [node[0]])
                visit(build(root), [])
                return sum(good)
        """),
        "random_input": random_tree_input(low=0, high=5, allow_empty=False),
        "brief": make_brief(
            "cb-count-good-nodes-in-binary-tree", "Count Unbeaten Nodes",
            "Can the candidate carry the maximum value seen so far down a traversal.",
            ["**Passes the path maximum down** through DFS or BFS.",
             "**Counts a node when its value is at least that maximum** (equal counts as good).",
             "**States O(n) time and O(h) space.**"],
            "compares only with the parent; counts equal values as not good.",
            "a correct traversal with the running maximum.",
            "the solution plus an iterative version for deep trees.",
            "For each node, re-walk its path from the root: O(n x h).",
            "DFS passing the maximum so far. O(n) time, O(h) space.",
            "A single node; equal values along a path; a decreasing chain.",
            "a correct DFS.",
            "the DFS unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-kth-smallest-integer-in-bst",
        "title": "K-th Smallest in a Search Tree",
        "text": "Given the root of a binary search tree (every node's left subtree holds smaller values and its right "
                "subtree larger ones) and an integer k, return the k-th smallest value in the tree, counting from 1.",
        "signature": "kthSmallest(root: root node of a binary search tree, k: integer) -> integer",
        "constraints": [TREE_FORMAT, "The tree has between 1 and 10^4 nodes", "All values are different",
                        "1 <= k <= the number of nodes"],
        "examples": [
            {"input": {"root": [5, 3, 8, 2, 4], "k": 3},
             "explanation": "In sorted order the values are 2, 3, 4, 5, 8, and the third is 4."},
            {"input": {"root": [2, 1], "k": 2}, "explanation": "The values are 1 and 2."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0],
        "solve": joined(BUILD_TREE, """
            def solve(root, k):
                stack, node = [], build(root)
                while True:
                    while node is not None:
                        stack.append(node)
                        node = node[1]
                    node = stack.pop()
                    k -= 1
                    if k == 0:
                        return node[0]
                    node = node[2]
        """),
        "brute": """
            def solve(root, k):
                return sorted(v for v in root if v is not None)[k - 1]
        """,
        "random_input": joined(SERIALIZE_TREE, """
            def random_input(rng):
                values = rng.sample(range(1, 40), rng.randint(1, 9))
                tree = None
                def insert(node, value):
                    if node is None:
                        return [value, None, None]
                    side = 1 if value < node[0] else 2
                    node[side] = insert(node[side], value)
                    return node
                for value in values:
                    tree = insert(tree, value)
                return {'root': serialize(tree), 'k': rng.randint(1, len(values))}
        """),
        "brief": make_brief(
            "cb-kth-smallest-integer-in-bst", "K-th Smallest in a Search Tree",
            "Can the candidate use in-order traversal of a BST and stop early at the k-th value.",
            ["**In-order traversal visits values in sorted order.**",
             "**Stops after k values** (iterative stack makes this easy).",
             "**States O(h + k) time.**",
             "**Discusses the follow-up**: with frequent queries and updates, store subtree sizes."],
            "collects all values and sorts (ignores the BST property) without discussion.",
            "a correct in-order traversal with an early stop.",
            "the iterative early-stop traversal plus the subtree-size follow-up.",
            "Collect all values and sort: O(n log n).",
            "Iterative in-order traversal, stopping at the k-th value. O(h + k) time, O(h) space.",
            "k = 1; k = n; a skewed tree.",
            "an in-order traversal.",
            "the traversal with an early stop.",
            "all of Mid plus the augmented-tree follow-up.",
        ),
    },
    {
        "slug": "cb-binary-tree-from-preorder-and-inorder-traversal",
        "title": "Rebuild a Tree From Two Walks",
        "text": "Given the pre-order walk (node, then left subtree, then right subtree) and the in-order walk (left "
                "subtree, then node, then right subtree) of a binary tree with all-different values, rebuild the tree "
                "and return its root.",
        "signature": "buildTree(preorder: list of integers, inorder: list of integers) -> root node of the tree",
        "constraints": ["The result is written in level order, with null for a missing child and no trailing nulls",
                        "1 <= preorder.length <= 3000", "inorder.length == preorder.length",
                        "All values are different, and both lists come from the same tree"],
        "examples": [
            {"input": {"preorder": [1, 2, 4, 3], "inorder": [4, 2, 1, 3]},
             "explanation": "1 is the root; 4 and 2 lie to its left in the in-order walk, with 4 under 2, and 3 lies to "
                            "its right."},
            {"input": {"preorder": [7], "inorder": [7]}, "explanation": "A single node."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(preorder, inorder):
                if sorted(preorder) != sorted(inorder) or len(set(preorder)) != len(preorder):
                    return 'the walks do not hold the same distinct values'
                return ''
        """,
        "solve": joined(SERIALIZE_TREE, """
            def solve(preorder, inorder):
                position = {value: i for i, value in enumerate(inorder)}
                next_root = [0]
                def build(low, high):
                    if low > high:
                        return None
                    value = preorder[next_root[0]]
                    next_root[0] += 1
                    node = [value, None, None]
                    node[1] = build(low, position[value] - 1)
                    node[2] = build(position[value] + 1, high)
                    return node
                return serialize(build(0, len(inorder) - 1))
        """),
        "brute": joined(SERIALIZE_TREE, """
            def solve(preorder, inorder):
                def build(pre, ino):
                    if not pre:
                        return None
                    root = pre[0]
                    split = ino.index(root)
                    return [root, build(pre[1:split + 1], ino[:split]), build(pre[split + 1:], ino[split + 1:])]
                return serialize(build(preorder, inorder))
        """),
        "random_input": """
            def random_input(rng):
                def grow(depth, pool):
                    if depth == 0 or not pool or rng.random() < 0.25:
                        return None
                    return [pool.pop(), grow(depth - 1, pool), grow(depth - 1, pool)]
                tree = None
                while tree is None:
                    pool = rng.sample(range(1, 50), 12)
                    tree = grow(rng.randint(1, 4), pool)
                pre, ino = [], []
                def walk(node):
                    if node is None:
                        return
                    pre.append(node[0])
                    walk(node[1])
                    ino.append(node[0])
                    walk(node[2])
                walk(tree)
                return {'preorder': pre, 'inorder': ino}
        """,
        "brief": make_brief(
            "cb-binary-tree-from-preorder-and-inorder-traversal", "Rebuild a Tree From Two Walks",
            "Can the candidate use pre-order to find each root and in-order to split its subtrees, recursively, "
            "without quadratic slicing.",
            ["**The first pre-order value is the root**; its in-order position splits left and right subtrees.",
             "**Uses a value-to-index map** for O(1) splits.",
             "**Advances a pre-order pointer** instead of slicing lists (O(n) instead of O(n^2)).",
             "**Explains why distinct values are needed.**"],
            "mixes up which walk gives the root; slicing and searching each level giving O(n^2) without noticing.",
            "a correct recursive rebuild, maybe with slicing.",
            "the O(n) version with a map and a pointer, plus the distinct-values requirement.",
            "Recursively slice both lists around the root: O(n^2).",
            "Recursion with an in-order index map and a moving pre-order pointer. O(n) time and space.",
            "A single node; left-only or right-only chains; a full tree.",
            "a correct rebuild with help.",
            "the rebuild unaided, ideally with a map.",
            "the O(n) version and the post-order variant.",
        ),
    },
    {
        "slug": "cb-house-robber-iii",
        "title": "Non-Adjacent Rewards in a Tree",
        "text": "Each node of a binary tree holds a reward. You may take any set of nodes, but never a node together "
                "with its parent. Given the root, return the largest total reward you can take.",
        "signature": "maxTreeReward(root: root node of a binary tree) -> integer",
        "constraints": [TREE_FORMAT, "The tree has between 1 and 10^4 nodes", "0 <= node value <= 10^4"],
        "examples": [
            {"input": {"root": [4, 1, 5, 2, 3]},
             "explanation": "2, 3 and 5 make 10, and none of them is the parent of another."},
            {"input": {"root": [2, 7]}, "explanation": "Taking only the child 7 beats taking only the root 2."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                tree = build(root)
                best = {}
                stack = [(tree, False)]
                while stack:
                    node, done = stack.pop()
                    if node is None:
                        continue
                    if not done:
                        stack += [(node, True), (node[1], False), (node[2], False)]
                        continue
                    take, skip = node[0], 0
                    for child in (node[1], node[2]):
                        if child is not None:
                            child_take, child_skip = best[id(child)]
                            take += child_skip
                            skip += max(child_take, child_skip)
                    best[id(node)] = (take, skip)
                return max(best[id(tree)])
        """),
        "brute": joined(BUILD_TREE, """
            from itertools import product

            def solve(root):
                nodes, parent = [], {}
                def collect(node, up):
                    if node is None:
                        return
                    parent[len(nodes)] = up
                    index = len(nodes)
                    nodes.append(node[0])
                    collect(node[1], index)
                    collect(node[2], index)
                collect(build(root), None)
                best = 0
                for choice in product((0, 1), repeat=len(nodes)):
                    if any(choice[i] and parent[i] is not None and choice[parent[i]] for i in range(len(nodes))):
                        continue
                    best = max(best, sum(v for v, c in zip(nodes, choice) if c))
                return best
        """),
        "random_input": random_tree_input(low=0, high=9, allow_empty=False).replace(
            "rng.randint(0, 5)", "rng.randint(1, 4)").replace("rng.randint(1, 5)", "rng.randint(1, 4)"),
        "brief": make_brief(
            "cb-house-robber-iii", "Non-Adjacent Rewards in a Tree",
            "Can the candidate do DP on a tree: each node returns its best total with and without itself taken.",
            ["**Returns a pair per node**: (best if taken, best if not taken).",
             "**Combines**: taken = value + children's not-taken; not taken = sum of each child's better option.",
             "**Explains why taking every other level fails.**",
             "**States O(n) time and O(h) space.**"],
            "alternating levels; recursion without memoization that recomputes grandchildren (exponential).",
            "memoized recursion on (node, can take), correct.",
            "the pair-returning post-order DP explained clearly.",
            "Try every set of nodes with no parent-child pair: exponential.",
            "Post-order DP returning (take, skip) per node. O(n) time, O(h) space.",
            "A single node; a chain; a large value deep in the tree.",
            "a memoized solution with help.",
            "the pair DP with a hint.",
            "the pair DP unaided, compared with the array version.",
        ),
    },
    {
        "slug": "cb-delete-leaves-with-a-given-value",
        "title": "Prune Leaves With a Value",
        "text": "Given the root of a binary tree and a value target, delete every leaf whose value is target. Keep "
                "going: a node that becomes a leaf after its children are deleted is deleted too if its value is "
                "target. Return the root of the resulting tree, or an empty tree if everything is deleted.",
        "signature": "pruneLeaves(root: root node of a binary tree, target: integer) -> root node of the tree",
        "constraints": [TREE_FORMAT + ", and the result the same way without trailing nulls",
                        "The tree has between 1 and 3000 nodes", "1 <= node value, target <= 1000"],
        "examples": [
            {"input": {"root": [5, 3, 5, 5, None, None, 5], "target": 5},
             "explanation": "The 5s at the bottom go, which makes the right 5 a leaf, so it goes too; 3 keeps the "
                            "root from becoming a leaf."},
            {"input": {"root": [1, 1, 1], "target": 1},
             "explanation": "Both leaves go, then the root becomes a leaf with value 1 and goes too."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root, target):
                def prune(node):
                    if node is None:
                        return None
                    node[1] = prune(node[1])
                    node[2] = prune(node[2])
                    if node[1] is None and node[2] is None and node[0] == target:
                        return None
                    return node
                return serialize(prune(build(root)))
        """),
        "brute": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root, target):
                tree = build(root)
                while tree is not None:
                    removed = False
                    if tree[1] is None and tree[2] is None and tree[0] == target:
                        return []
                    stack = [tree]
                    while stack:
                        node = stack.pop()
                        for side in (1, 2):
                            child = node[side]
                            if child is None:
                                continue
                            if child[1] is None and child[2] is None and child[0] == target:
                                node[side] = None
                                removed = True
                            else:
                                stack.append(child)
                    if not removed:
                        break
                return serialize(tree)
        """),
        "random_input": random_tree_input("arguments['target'] = rng.randint(1, 2)", low=1, high=2, allow_empty=False),
        "brief": make_brief(
            "cb-delete-leaves-with-a-given-value", "Prune Leaves With a Value",
            "Can the candidate see that a post-order traversal handles the cascading deletions in one pass.",
            ["**Prunes children first (post-order)**, then checks whether the node itself became a deletable "
             "leaf.",
             "**Returns the (possibly empty) subtree** so the parent can relink.",
             "**Explains why one pass suffices** (children are final before the parent is checked).",
             "**States O(n) time.**"],
            "deletes only original leaves; repeats full passes without seeing post-order handles it.",
            "a correct post-order solution.",
            "post-order with the one-pass argument and the empty-tree case.",
            "Repeat passes deleting target leaves until none remain: O(n^2) worst case.",
            "One post-order pass returning the pruned subtree. O(n) time, O(h) space.",
            "The whole tree deleted; target absent; a chain of target values.",
            "a correct solution with help on the cascade.",
            "post-order unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-kth-largest-element-in-an-array",
        "title": "K-th Largest Value",
        "text": "Given a list nums and an integer k, return the k-th largest value in sorted order, counting repeated "
                "values separately (in 5, 5, 4 the 2nd largest is 5). Try to do better than sorting the whole list.",
        "signature": "kthLargest(nums: list of integers, k: integer) -> integer",
        "constraints": ["1 <= k <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4"],
        "examples": [
            {"input": {"nums": [7, 4, 9, 4, 1], "k": 2}, "explanation": "Sorted from largest: 9, 7, 4, 4, 1."},
            {"input": {"nums": [2, 2, 1], "k": 2}, "explanation": "The two 2s count separately, so the 2nd largest is 2."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(nums, k):
                heap = []
                for value in nums:
                    heapq.heappush(heap, value)
                    if len(heap) > k:
                        heapq.heappop(heap)
                return heap[0]
        """,
        "brute": """
            def solve(nums, k):
                return sorted(nums, reverse=True)[k - 1]
        """,
        "random_input": """
            def random_input(rng):
                nums = [rng.randint(-5, 5) for _ in range(rng.randint(1, 9))]
                return {'nums': nums, 'k': rng.randint(1, len(nums))}
        """,
        "brief": make_brief(
            "cb-kth-largest-element-in-an-array", "K-th Largest Value",
            "Can the candidate go beyond sorting: a size-k min-heap, or quickselect with average O(n).",
            ["**Size-k min-heap**: O(n log k).",
             "**Quickselect**: partition around a pivot and recurse into one side, average O(n), worst O(n^2) "
             "(randomized pivots).",
             "**Counts duplicates separately.**",
             "**Compares the approaches** (memory, worst case, streaming)."],
            "sorts and stops there without discussion; a max-heap of everything without justification.",
            "the size-k heap with complexity.",
            "quickselect implemented correctly with the pivot discussion, plus the heap.",
            "Sort and index: O(n log n).",
            "Quickselect, average O(n); or a size-k min-heap, O(n log k).",
            "k = 1; k = n; many duplicates; negative values.",
            "sorting, then the heap with a hint.",
            "the heap unaided, quickselect discussed.",
            "quickselect unaided with the worst-case discussion.",
        ),
    },
    {
        "slug": "cb-single-threaded-cpu",
        "title": "Single-Threaded Task Order",
        "text": "tasks[i] = [enqueueTime, processingTime] means task i becomes available at enqueueTime and takes "
                "processingTime to run. A single CPU runs one task at a time to completion. Whenever it is idle and "
                "tasks are available, it starts the available task with the shortest processing time, breaking ties "
                "by the smaller index. If it is idle and nothing is available, it waits for the next task to arrive. A task is "
                "available from its enqueueTime on, including a task arriving at the moment another finishes. "
                "Return the order in which the tasks run, as indices.",
        "signature": "taskOrder(tasks: list of pairs of integers [enqueueTime, processingTime]) -> list of integers",
        "constraints": ["1 <= tasks.length <= 10^5", "1 <= enqueueTime, processingTime <= 10^9"],
        "examples": [
            {"input": {"tasks": [[1, 3], [2, 1], [2, 2]]},
             "explanation": "Task 0 runs from 1 to 4; then tasks 1 and 2 are both waiting, and task 1 is shorter."},
            {"input": {"tasks": [[5, 2], [5, 2], [1, 4]]},
             "explanation": "Task 2 runs from 1 to 5; then tasks 0 and 1 tie on length, so the smaller index goes first."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(tasks):
                order = sorted(range(len(tasks)), key=lambda i: tasks[i][0])
                available, result = [], []
                time, i = 0, 0
                while len(result) < len(tasks):
                    if not available and time < tasks[order[i]][0]:
                        time = tasks[order[i]][0]
                    while i < len(order) and tasks[order[i]][0] <= time:
                        heapq.heappush(available, (tasks[order[i]][1], order[i]))
                        i += 1
                    length, index = heapq.heappop(available)
                    time += length
                    result.append(index)
                return result
        """,
        "brute": """
            def solve(tasks):
                done, result, time = set(), [], 0
                while len(result) < len(tasks):
                    ready = [i for i in range(len(tasks)) if i not in done and tasks[i][0] <= time]
                    if not ready:
                        time = min(tasks[i][0] for i in range(len(tasks)) if i not in done)
                        continue
                    pick = min(ready, key=lambda i: (tasks[i][1], i))
                    done.add(pick)
                    result.append(pick)
                    time += tasks[pick][1]
                return result
        """,
        "random_input": """
            def random_input(rng):
                return {'tasks': [[rng.randint(1, 8), rng.randint(1, 4)] for _ in range(rng.randint(1, 7))]}
        """,
        "brief": make_brief(
            "cb-single-threaded-cpu", "Single-Threaded Task Order",
            "Can the candidate simulate a scheduler with tasks sorted by arrival and a min-heap of available tasks "
            "keyed by (length, index).",
            ["**Sorts tasks by enqueue time** (keeping original indices).",
             "**Pushes arrived tasks into a heap** keyed by (processing time, index).",
             "**Jumps the clock forward** when idle with nothing available.",
             "**States O(n log n) time.**"],
            "sorts once by processing time and ignores arrival; steps the clock one unit at a time (too slow for "
            "10^9).",
            "a correct heap simulation.",
            "the simulation with the idle jump and the tie-breaking explained.",
            "At each decision, scan all unfinished tasks for the best available one: O(n^2).",
            "Sort by arrival, min-heap of available tasks, jump the clock when idle. O(n log n).",
            "Simultaneous arrivals; ties on length; long idle gaps.",
            "a correct but slower simulation.",
            "the heap simulation with the idle jump.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-car-pooling",
        "title": "Car Pooling Capacity",
        "text": "A vehicle with capacity seats drives east only. trips[i] = [passengers, from, to] means that many "
                "passengers board at kilometer from and leave at kilometer to. Passengers leaving at a point get off "
                "before anyone boards there. Return true if every trip fits without ever exceeding capacity, and "
                "false otherwise.",
        "signature": "canCarpool(trips: list of triples of integers [passengers, from, to], capacity: integer) -> "
                     "boolean",
        "constraints": ["1 <= trips.length <= 1000", "1 <= passengers <= 100", "0 <= from < to <= 1000",
                        "1 <= capacity <= 10^5"],
        "examples": [
            {"input": {"trips": [[2, 1, 4], [3, 4, 6]], "capacity": 4},
             "explanation": "The first group gets off at kilometer 4 just as the second boards."},
            {"input": {"trips": [[3, 0, 3], [2, 2, 5]], "capacity": 4},
             "explanation": "Between kilometers 2 and 3 there are 5 passengers on board."},
        ],
        "compare": "exact",
        "solve": """
            def solve(trips, capacity):
                change = {}
                for passengers, start, end in trips:
                    change[start] = change.get(start, 0) + passengers
                    change[end] = change.get(end, 0) - passengers
                load = 0
                for point in sorted(change):
                    load += change[point]
                    if load > capacity:
                        return False
                return True
        """,
        "brute": """
            def solve(trips, capacity):
                last = max(end for _, _, end in trips)
                for point in range(last):
                    if sum(p for p, start, end in trips if start <= point < end) > capacity:
                        return False
                return True
        """,
        "random_input": """
            def random_input(rng):
                trips = []
                for _ in range(rng.randint(1, 5)):
                    start = rng.randint(0, 8)
                    trips.append([rng.randint(1, 4), start, start + rng.randint(1, 4)])
                return {'trips': trips, 'capacity': rng.randint(1, 8)}
        """,
        "brief": make_brief(
            "cb-car-pooling", "Car Pooling Capacity",
            "Can the candidate turn intervals into boarding and leaving events (a sweep or a difference array) and "
            "apply the leave-before-board rule.",
            ["**Records +passengers at from and -passengers at to**, then sweeps in order.",
             "**Applies 'leave before board'** at the same point (net change, or ordering drops first).",
             "**Uses a difference array** for small coordinates, or sorting for large ones.",
             "**States complexity**: O(n log n) with sorting, O(n + max coordinate) with an array."],
            "checks only pairs of overlapping trips; boards before dropping off at the same point.",
            "a correct sweep or difference array.",
            "the sweep with the tie rule explained and both implementations compared.",
            "Check the load at every kilometer: O(max coordinate x n).",
            "Net change per point, swept in order. O(n log n), or O(n + 1000) with an array.",
            "Back-to-back trips; one trip over capacity; many trips starting together.",
            "a correct check, maybe slower.",
            "the sweep or difference array unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-matchsticks-to-square",
        "title": "Make a Square From Sticks",
        "text": "sticks[i] is the length of a stick. Using every stick exactly once, without breaking any, return true "
                "if they can be arranged into the four equal sides of a square, and false otherwise.",
        "signature": "makesSquare(sticks: list of integers) -> boolean",
        "constraints": ["1 <= sticks.length <= 15", "1 <= sticks[i] <= 10^8"],
        "examples": [
            {"input": {"sticks": [1, 3, 2, 2, 4, 4]}, "explanation": "1 + 3, 2 + 2, 4 and 4 make four sides of 4."},
            {"input": {"sticks": [3, 3, 3, 3, 4]},
             "explanation": "The sticks total 16, so each side must be 4, and the 3s can't make 4."},
        ],
        "compare": "exact",
        "solve": """
            def solve(sticks):
                total = sum(sticks)
                if total % 4:
                    return False
                side = total // 4
                ordered = sorted(sticks, reverse=True)
                if ordered[0] > side:
                    return False
                sides = [0] * 4
                def place(i):
                    if i == len(ordered):
                        return True
                    tried = set()
                    for s in range(4):
                        if sides[s] + ordered[i] <= side and sides[s] not in tried:
                            tried.add(sides[s])
                            sides[s] += ordered[i]
                            if place(i + 1):
                                return True
                            sides[s] -= ordered[i]
                    return False
                return place(0)
        """,
        "brute": """
            from itertools import product

            def solve(sticks):
                total = sum(sticks)
                if total % 4:
                    return False
                for assignment in product(range(4), repeat=len(sticks)):
                    sums = [0] * 4
                    for stick, s in zip(sticks, assignment):
                        sums[s] += stick
                    if len(set(sums)) == 1:
                        return True
                return False
        """,
        "random_input": """
            def random_input(rng):
                return {'sticks': [rng.randint(1, 4) for _ in range(rng.randint(1, 7))]}
        """,
        "brief": make_brief(
            "cb-matchsticks-to-square", "Make a Square From Sticks",
            "Can the candidate write a pruned backtracking search assigning sticks to four sides.",
            ["**Checks the total is divisible by 4** and no stick exceeds a side.",
             "**Places sticks largest first** into sides, backtracking on overflow.",
             "**Prunes symmetric choices** (skip sides with the same current length).",
             "**Discusses complexity** (O(4^n) worst case) and a bitmask DP alternative."],
            "greedy filling; doesn't use every stick; no pruning, too slow at 15 sticks.",
            "correct backtracking with the divisibility check.",
            "backtracking with sorting and symmetry pruning, plus the bitmask DP alternative.",
            "Assign each stick to one of four sides in every way: O(4^n).",
            "Backtracking, largest sticks first, skipping equal-length sides. Worst O(4^n), fast in practice.",
            "Fewer than four sticks; a stick longer than a side; total not divisible by 4.",
            "correct backtracking with help on pruning.",
            "backtracking with pruning.",
            "all of Mid plus the bitmask DP.",
        ),
    },
]
