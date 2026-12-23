"""Batch 8: ten Easy problems (trees, small DP and math). See write_batch.py for the shape."""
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

# a random tree as a level-order list; `name` is the argument it fills
def random_tree(name, allow_empty=True):
    minimum = 0 if allow_empty else 1
    return f"""
    def random_input(rng):
        def grow(depth):
            if depth == 0 or rng.random() < 0.3:
                return None
            return [rng.randint(-9, 9), grow(depth - 1), grow(depth - 1)]
        tree = None
        while True:
            tree = grow(rng.randint({minimum}, 5))
            if tree is not None or {minimum} == 0:
                break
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
        return {{'{name}': values}}
"""


TREE_DIAGRAM = """
    def diagram(root):
        return draw_tree(root)
"""

TWO_TREES_DIAGRAM = """
    def diagram(**trees):
        parts = []
        for name, values in trees.items():
            parts.append(name + ':\\n' + draw_tree(values))
        return '\\n\\n'.join(parts)
"""

TREE_FORMAT = "The examples write a tree in level order, with null for a missing child"

PROBLEMS = [
    {
        "slug": "cb-binary-tree-preorder-traversal",
        "title": "Pre-Order Tree Walk",
        "text": "Given the root of a binary tree, return its values in pre-order: for every node, the node's own "
                "value, then all of its left subtree's values, then all of its right subtree's values.",
        "signature": "preorder(root: root node of a binary tree) -> list of integers",
        "constraints": [TREE_FORMAT, "The tree has between 0 and 100 nodes", "-100 <= node value <= 100"],
        "examples": [
            {"input": {"root": [1, None, 2, 3]}, "explanation": "1 first, then its right child 2, then 2's left child 3."},
            {"input": {"root": [4, 2, 6, 1, 3]}, "explanation": "4, then the left subtree 2, 1, 3, then 6."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                values, stack = [], [build(root)]
                while stack:
                    node = stack.pop()
                    if node is None:
                        continue
                    values.append(node[0])
                    stack.append(node[2])
                    stack.append(node[1])
                return values
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                def walk(node):
                    if node is None:
                        return []
                    return [node[0]] + walk(node[1]) + walk(node[2])
                return walk(build(root))
        """),
        "random_input": random_tree("root"),
        "brief": make_brief(
            "cb-binary-tree-preorder-traversal", "Pre-Order Tree Walk",
            "Can the candidate traverse a tree recursively and iteratively, getting the node-left-right order "
            "right.",
            ["**Writes the recursive traversal** in node, left, right order.",
             "**Writes the iterative version** with a stack, pushing the right child before the left.",
             "**States O(n) time and O(h) space.**"],
            "wrong order; the iterative version pushes children in the wrong order.",
            "correct recursive and iterative versions.",
            "both versions, the push-order reason explained, and O(h) space discussed.",
            "Recursive traversal: O(n) time, O(h) stack.",
            "Iterative traversal with an explicit stack. O(n) time, O(h) space.",
            "Empty tree; a single node; one-sided chains.",
            "a correct recursive traversal.",
            "both versions.",
            "both versions plus Morris traversal.",
        ),
    },
    {
        "slug": "cb-binary-tree-postorder-traversal",
        "title": "Post-Order Tree Walk",
        "text": "Given the root of a binary tree, return its values in post-order: for every node, all of its left "
                "subtree's values, then all of its right subtree's values, then the node's own value.",
        "signature": "postorder(root: root node of a binary tree) -> list of integers",
        "constraints": [TREE_FORMAT, "The tree has between 0 and 100 nodes", "-100 <= node value <= 100"],
        "examples": [
            {"input": {"root": [1, None, 2, 3]}, "explanation": "3 comes first, then its parent 2, and the root 1 last."},
            {"input": {"root": [4, 2, 6, 1, 3]}, "explanation": "The left subtree gives 1, 3, 2, then 6, then 4."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                values, stack = [], [build(root)]
                while stack:
                    node = stack.pop()
                    if node is None:
                        continue
                    values.append(node[0])
                    stack.append(node[1])
                    stack.append(node[2])
                return values[::-1]
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                def walk(node):
                    if node is None:
                        return []
                    return walk(node[1]) + walk(node[2]) + [node[0]]
                return walk(build(root))
        """),
        "random_input": random_tree("root"),
        "brief": make_brief(
            "cb-binary-tree-postorder-traversal", "Post-Order Tree Walk",
            "Can the candidate do the hardest of the three traversals iteratively: either reversing a "
            "node-right-left walk or tracking the last visited node.",
            ["**Writes the recursive traversal** in left, right, node order.",
             "**Gives an iterative version**: reverse of node-right-left, or one stack with a last-visited "
             "pointer.",
             "**States O(n) time and O(h) space.**"],
            "wrong order; an iterative version that outputs a node before its right subtree.",
            "correct recursive version and a working iterative one.",
            "both iterative techniques explained, with their trade-offs.",
            "Recursive traversal: O(n) time, O(h) stack.",
            "Iterative: collect node-right-left with a stack, then reverse. O(n) time, O(n) space.",
            "Empty tree; a single node; one-sided chains.",
            "a correct recursive traversal.",
            "an iterative version.",
            "the single-stack, last-visited version and why it uses O(h) space.",
        ),
    },
    {
        "slug": "cb-invert-a-binary-tree",
        "title": "Mirror a Binary Tree",
        "text": "Given the root of a binary tree, swap the left and right children of every node, and return the "
                "root of the mirrored tree.",
        "signature": "mirrorTree(root: root node of a binary tree) -> root node of the mirrored tree",
        "constraints": [TREE_FORMAT + ", and the result the same way without trailing nulls",
                        "The tree has between 0 and 100 nodes", "-100 <= node value <= 100"],
        "examples": [
            {"input": {"root": [5, 3, 8, 1, 4]},
             "explanation": "8 and 3 trade places under 5, and 3's children 1 and 4 trade places too."},
            {"input": {"root": [2, 1]}, "explanation": "The left child 1 becomes a right child."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root):
                tree = build(root)
                stack = [tree]
                while stack:
                    node = stack.pop()
                    if node is None:
                        continue
                    node[1], node[2] = node[2], node[1]
                    stack.append(node[1])
                    stack.append(node[2])
                return serialize(tree)
        """),
        "brute": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root):
                def mirror(node):
                    if node is None:
                        return None
                    return [node[0], mirror(node[2]), mirror(node[1])]
                return serialize(mirror(build(root)))
        """),
        "random_input": random_tree("root"),
        "brief": make_brief(
            "cb-invert-a-binary-tree", "Mirror a Binary Tree",
            "Can the candidate apply one operation to every node with a recursive or iterative traversal.",
            ["**Swaps the children of every node**, recursively or with a stack or queue.",
             "**Returns the root** (the same node, now mirrored).",
             "**States O(n) time and O(h) space** (O(w) for BFS)."],
            "swaps only the root's children; creates a new tree but loses values.",
            "a correct recursive or iterative solution with complexity.",
            "both versions and their space costs.",
            "Recursively build a mirrored copy: O(n) time and space.",
            "Swap children in place during any traversal. O(n) time, O(h) space.",
            "Empty tree; a single node; one-sided chains.",
            "a correct recursive solution.",
            "recursive and iterative versions.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-depth-of-binary-tree",
        "title": "Depth of a Binary Tree",
        "text": "Given the root of a binary tree, return its depth: the number of nodes on the longest path from the "
                "root down to a leaf. An empty tree has depth 0.",
        "signature": "maxDepth(root: root node of a binary tree) -> integer",
        "constraints": [TREE_FORMAT, "The tree has between 0 and 10^4 nodes", "-100 <= node value <= 100"],
        "examples": [
            {"input": {"root": [3, 9, 20, None, None, 15, 7]},
             "explanation": "The path 3, 20, 15 has 3 nodes, the most of any root-to-leaf path."},
            {"input": {"root": [1, None, 2]}, "explanation": "The only path is 1, 2."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                tree = build(root)
                depth, level = 0, [tree] if tree else []
                while level:
                    depth += 1
                    level = [child for node in level for child in (node[1], node[2]) if child]
                return depth
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                def depth(node):
                    if node is None:
                        return 0
                    return 1 + max(depth(node[1]), depth(node[2]))
                return depth(build(root))
        """),
        "random_input": random_tree("root"),
        "brief": make_brief(
            "cb-depth-of-binary-tree", "Depth of a Binary Tree",
            "Can the candidate express a tree property recursively, and also compute it with BFS levels.",
            ["**Recursive definition**: 1 + max(depth(left), depth(right)), with 0 for an empty tree.",
             "**Or counts BFS levels.**",
             "**States O(n) time** and the recursion-depth concern on a 10^4-node chain."],
            "counts edges instead of nodes; adds both subtree depths.",
            "a correct recursive or BFS solution with complexity.",
            "both versions, with the deep-chain stack issue handled.",
            "Recursion: O(n) time, O(h) stack.",
            "BFS counting levels (or recursion). O(n) time.",
            "Empty tree (0); a single node (1); a long chain.",
            "a correct recursive solution.",
            "recursive and BFS versions.",
            "all of Mid quickly, with the stack-depth concern.",
        ),
    },
    {
        "slug": "cb-same-binary-tree",
        "title": "Identical Trees",
        "text": "Given the roots of two binary trees p and q, return true if they are identical: the same shape, with "
                "the same value at every position. Otherwise return false.",
        "signature": "sameTree(p: root node of a binary tree, q: root node of a binary tree) -> boolean",
        "constraints": [TREE_FORMAT, "Each tree has between 0 and 100 nodes", "-10^4 <= node value <= 10^4"],
        "examples": [
            {"input": {"p": [1, 2, 3], "q": [1, 2, 3]}, "explanation": "Same shape, same values everywhere."},
            {"input": {"p": [1, 2], "q": [1, None, 2]},
             "explanation": "2 is a left child in p but a right child in q."},
        ],
        "compare": "exact",
        "diagram": TWO_TREES_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(p, q):
                stack = [(build(p), build(q))]
                while stack:
                    a, b = stack.pop()
                    if a is None and b is None:
                        continue
                    if a is None or b is None or a[0] != b[0]:
                        return False
                    stack.append((a[1], b[1]))
                    stack.append((a[2], b[2]))
                return True
        """),
        "brute": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(p, q):
                return serialize(build(p)) == serialize(build(q))
        """),
        "random_input": """
            def random_input(rng):
                def grow(depth):
                    if depth == 0 or rng.random() < 0.3:
                        return None
                    return [rng.randint(0, 2), grow(depth - 1), grow(depth - 1)]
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
                p = serialize(grow(rng.randint(0, 3)))
                q = list(p) if rng.random() < 0.5 else serialize(grow(rng.randint(0, 3)))
                return {'p': p, 'q': q}
        """,
        "brief": make_brief(
            "cb-same-binary-tree", "Identical Trees",
            "Can the candidate compare two trees in lockstep, handling the cases where one side is missing.",
            ["**Compares both trees together**: both empty is equal, one empty is not, values must match, then "
             "both children.",
             "**Recursive or iterative** with a stack or queue of pairs.",
             "**States O(min(n, m)) time** (stops at the first difference) and O(h) space."],
            "compares only values in some traversal (two different shapes can share an in-order walk).",
            "a correct lockstep comparison with complexity.",
            "lockstep comparison with the traversal-only pitfall explained.",
            "Serialize both trees with null markers and compare: O(n + m).",
            "Recursive lockstep comparison. O(min(n, m)) time, O(h) space.",
            "Both empty; one empty; same values in different shapes.",
            "a correct recursive comparison.",
            "recursive and iterative versions.",
            "all of Mid quickly, plus why a plain traversal isn't enough.",
        ),
    },
    {
        "slug": "cb-subtree-of-a-binary-tree",
        "title": "Tree Inside Another Tree",
        "text": "Given the roots of two binary trees root and subRoot, return true if some node of root, together with "
                "all of its descendants, is identical to subRoot (the same shape and the same values). Otherwise "
                "return false.",
        "signature": "containsSubtree(root: root node of a binary tree, subRoot: root node of a binary tree) -> boolean",
        "constraints": [TREE_FORMAT, "root has between 1 and 2000 nodes", "subRoot has between 1 and 1000 nodes",
                        "-10^4 <= node value <= 10^4"],
        "examples": [
            {"input": {"root": [3, 4, 5, 1, 2], "subRoot": [4, 1, 2]},
             "explanation": "The node 4 in root has exactly the children 1 and 2, like subRoot."},
            {"input": {"root": [3, 4, 5, 1, 2, None, None, None, None, 0], "subRoot": [4, 1, 2]},
             "explanation": "The node 4 in root also has the descendant 0, which subRoot lacks."},
        ],
        "compare": "exact",
        "diagram": TWO_TREES_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root, subRoot):
                def same(a, b):
                    stack = [(a, b)]
                    while stack:
                        x, y = stack.pop()
                        if x is None and y is None:
                            continue
                        if x is None or y is None or x[0] != y[0]:
                            return False
                        stack += [(x[1], y[1]), (x[2], y[2])]
                    return True
                target = build(subRoot)
                stack = [build(root)]
                while stack:
                    node = stack.pop()
                    if node is None:
                        continue
                    if same(node, target):
                        return True
                    stack += [node[1], node[2]]
                return False
        """),
        "brute": joined(BUILD_TREE, SERIALIZE_TREE, """
            def solve(root, subRoot):
                target = serialize(build(subRoot))
                found = []
                def visit(node):
                    if node is None:
                        return
                    found.append(serialize(node) == target)
                    visit(node[1])
                    visit(node[2])
                visit(build(root))
                return any(found)
        """),
        "random_input": """
            def random_input(rng):
                def grow(depth):
                    if depth == 0 or rng.random() < 0.3:
                        return None
                    return [rng.randint(0, 2), grow(depth - 1), grow(depth - 1)]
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
                root = None
                while root is None:
                    root = grow(rng.randint(1, 4))
                if rng.random() < 0.5:
                    node = root
                    while rng.random() < 0.6 and (node[1] or node[2]):
                        node = node[1] if node[1] and (not node[2] or rng.random() < 0.5) else node[2]
                    sub = node
                else:
                    sub = None
                    while sub is None:
                        sub = grow(rng.randint(1, 3))
                return {'root': serialize(root), 'subRoot': serialize(sub)}
        """,
        "brief": make_brief(
            "cb-subtree-of-a-binary-tree", "Tree Inside Another Tree",
            "Can the candidate combine a traversal with a same-tree check, and see why matching must include every "
            "descendant.",
            ["**Checks same-tree at each node** of root.",
             "**Requires the whole subtree to match**, not just a prefix of it (the 0 in example 2).",
             "**States O(n x m) time** for the direct approach; may mention serialization with markers plus string "
             "matching, or hashing, for O(n + m)."],
            "matches only values along one path; ignores extra descendants.",
            "a correct traversal plus same-tree check, with O(n x m).",
            "the direct solution plus an O(n + m) idea with the null-marker pitfall explained.",
            "For every node, compare its subtree with subRoot: O(n x m).",
            "Same as brute force in practice; O(n + m) with marked serialization and KMP, or Merkle hashing.",
            "subRoot equal to root; a match that has extra descendants; repeated values.",
            "a correct direct solution.",
            "the direct solution with complexity.",
            "an O(n + m) approach explained correctly.",
        ),
    },
    {
        "slug": "cb-sum-of-all-subset-xor-totals",
        "title": "Sum of Subset XOR Totals",
        "text": "A subset's XOR total is the bitwise XOR of its values, or 0 for the empty subset. Given a list nums, "
                "return the sum of the XOR totals of all its subsets. Subsets are chosen by position, so equal "
                "values at different positions make different subsets.",
        "signature": "subsetXorSum(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 12", "1 <= nums[i] <= 20"],
        "examples": [
            {"input": {"nums": [1, 3]},
             "explanation": "The subsets give 0, 1, 3 and 1 XOR 3 = 2, which add up to 6."},
            {"input": {"nums": [5, 1, 6]},
             "explanation": "The eight subsets' XOR totals add up to 28."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                combined = 0
                for value in nums:
                    combined |= value
                return combined << (len(nums) - 1)
        """,
        "brute": """
            def solve(nums):
                total = 0
                for mask in range(1 << len(nums)):
                    value = 0
                    for i, number in enumerate(nums):
                        if mask >> i & 1:
                            value ^= number
                    total += value
                return total
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(1, 20) for _ in range(rng.randint(1, 8))]}
        """,
        "brief": make_brief(
            "cb-sum-of-all-subset-xor-totals", "Sum of Subset XOR Totals",
            "Can the candidate enumerate subsets with backtracking or bitmasks, and, as a stretch, find the "
            "closed form.",
            ["**Enumerates all 2^n subsets** with backtracking or a bitmask loop.",
             "**Computes each XOR incrementally** during backtracking instead of from scratch.",
             "**Finds the O(n) formula**: a bit set in any value is set in exactly half of the subsets, so the "
             "answer is (OR of all values) x 2^(n-1).",
             "**States complexity** for each approach."],
            "only counts non-empty subsets wrongly, or sums values instead of XOR.",
            "a correct 2^n enumeration with complexity.",
            "the enumeration plus the bitwise-OR formula with its argument.",
            "Enumerate every subset and XOR its values: O(n x 2^n).",
            "OR of all values times 2^(n-1). O(n).",
            "One element; repeated values; all equal values.",
            "a correct enumeration.",
            "backtracking with incremental XOR.",
            "the closed form with a clear proof.",
        ),
    },
    {
        "slug": "cb-verifying-an-alien-dictionary",
        "title": "Sorted in an Alien Alphabet",
        "text": "An alien language uses the 26 lowercase English letters in a different order, given as the string "
                "order. Return true if words is sorted in this language's dictionary order, and false otherwise. "
                "Two words compare by their first differing letter, using order; if one word is a prefix of the "
                "other, the shorter word comes first.",
        "signature": "isAlienSorted(words: list of strings, order: string) -> boolean",
        "constraints": ["1 <= words.length <= 100", "1 <= words[i].length <= 20",
                        "order has all 26 lowercase English letters, each once",
                        "words contain only lowercase English letters"],
        "examples": [
            {"input": {"words": ["cat", "act"], "order": "cabdefghijklmnopqrstuvwxyz"},
             "explanation": "c comes before a in this alphabet, so cat comes before act."},
            {"input": {"words": ["apple", "app"], "order": "abcdefghijklmnopqrstuvwxyz"},
             "explanation": "app is a prefix of apple, so it should come first."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(words, order):
                return '' if sorted(order) == list('abcdefghijklmnopqrstuvwxyz') else 'order is not a permutation of a-z'
        """,
        "solve": """
            def solve(words, order):
                rank = {letter: i for i, letter in enumerate(order)}
                for first, second in zip(words, words[1:]):
                    for a, b in zip(first, second):
                        if a != b:
                            if rank[a] > rank[b]:
                                return False
                            break
                    else:
                        if len(first) > len(second):
                            return False
                return True
        """,
        "brute": """
            def solve(words, order):
                rank = {letter: i for i, letter in enumerate(order)}
                keys = [[rank[letter] for letter in word] for word in words]
                return keys == sorted(keys)
        """,
        "random_input": """
            def random_input(rng):
                letters = list('abcdefghijklmnopqrstuvwxyz')
                rng.shuffle(letters)
                words = [''.join(rng.choice('abc') for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 4))]
                return {'words': words, 'order': ''.join(letters)}
        """,
        "brief": make_brief(
            "cb-verifying-an-alien-dictionary", "Sorted in an Alien Alphabet",
            "Can the candidate implement a custom string comparison and check sortedness with adjacent pairs.",
            ["**Maps each letter to its rank** for O(1) comparisons.",
             "**Compares only adjacent words**, explaining why that suffices (transitivity).",
             "**Handles the prefix rule** (a longer word whose prefix is the next word is out of order).",
             "**States O(total characters) time.**"],
            "compares all pairs; ignores the prefix case; compares with the normal alphabet.",
            "a correct adjacent-pair check with the prefix case.",
            "the check with the transitivity argument and complexity.",
            "Convert each word to rank lists and compare with a sorted copy: O(S log n).",
            "Compare each adjacent pair at the first differing letter. O(S), S the total characters.",
            "Identical words; a word that is a prefix of the next; a single word.",
            "a correct check with the prefix case after a hint.",
            "the check unaided.",
            "all of Mid quickly, plus the reverse problem (derive the order from sorted words).",
        ),
    },
    {
        "slug": "cb-min-cost-climbing-stairs",
        "title": "Cheapest Climb Up the Stairs",
        "text": "cost[i] is the cost of stepping on stair i. You start on stair 0 or stair 1, paying its cost, and each "
                "move climbs 1 or 2 stairs, paying the cost of the stair you land on. The top is one step past the "
                "last stair and costs nothing. Return the smallest total cost to reach the top.",
        "signature": "minClimbCost(cost: list of integers) -> integer",
        "constraints": ["2 <= cost.length <= 1000", "0 <= cost[i] <= 999"],
        "examples": [
            {"input": {"cost": [3, 8, 2, 9, 4]},
             "explanation": "Stepping on stairs 0, 2 and 4 costs 3 + 2 + 4 = 9, then one more step reaches the top."},
            {"input": {"cost": [7, 1]}, "explanation": "Start on stair 1, pay 1, and climb 1 step to the top."},
        ],
        "compare": "exact",
        "solve": """
            def solve(cost):
                previous, current = cost[0], cost[1]
                for value in cost[2:]:
                    previous, current = current, value + min(previous, current)
                return min(previous, current)
        """,
        "brute": """
            def solve(cost):
                n = len(cost)
                def best(i):
                    if i >= n:
                        return 0
                    return cost[i] + min(best(i + 1), best(i + 2))
                return min(best(0), best(1))
        """,
        "random_input": """
            def random_input(rng):
                return {'cost': [rng.randint(0, 9) for _ in range(rng.randint(2, 12))]}
        """,
        "brief": make_brief(
            "cb-min-cost-climbing-stairs", "Cheapest Climb Up the Stairs",
            "Can the candidate define a small DP (cheapest cost to stand on stair i) with the right base cases and "
            "the right final answer.",
            ["**Defines best(i) = cost[i] + min(best(i-1), best(i-2))** with both starting stairs as base cases.",
             "**Takes the answer as min(best(n-1), best(n-2))**, since the top can be reached from either.",
             "**Uses two variables** for O(1) space; states O(n) time."],
            "returns best(n-1) only; greedy cheapest-next-step choices.",
            "a correct DP with complexity.",
            "the O(1)-space DP with the base cases and final step explained.",
            "Recursively try both moves from each stair: O(2^n).",
            "Bottom-up DP with two variables. O(n) time, O(1) space.",
            "Two stairs; zero costs; a very expensive stair that must be skipped.",
            "a correct DP.",
            "the O(1)-space DP.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-n-th-tribonacci-number",
        "title": "Tribonacci Number",
        "text": "The tribonacci sequence starts T0 = 0, T1 = 1, T2 = 1, and every later term is the sum of the three "
                "terms before it. Given n, return Tn.",
        "signature": "tribonacci(n: integer) -> integer",
        "constraints": ["0 <= n <= 37", "The answer fits in a 32-bit integer"],
        "examples": [
            {"input": {"n": 4}, "explanation": "The sequence goes 0, 1, 1, 2, 4."},
            {"input": {"n": 0}, "explanation": "T0 is 0."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n):
                a, b, c = 0, 1, 1
                for _ in range(n):
                    a, b, c = b, c, a + b + c
                return a
        """,
        "brute": """
            def solve(n):
                terms = [0, 1, 1]
                while len(terms) <= n:
                    terms.append(sum(terms[-3:]))
                return terms[n]
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(0, 37)}
        """,
        "brief": make_brief(
            "cb-n-th-tribonacci-number", "Tribonacci Number",
            "A warm-up DP: can the candidate avoid exponential recursion and keep only the last three terms.",
            ["**Iterates with three variables**, or memoizes the recursion.",
             "**Explains why plain recursion is exponential.**",
             "**Handles n = 0, 1, 2.** States O(n) time, O(1) space."],
            "plain exponential recursion; wrong base cases.",
            "a correct iterative solution.",
            "the O(1)-space loop, base cases right, and the exponential pitfall explained.",
            "Recursive definition without memoization: exponential.",
            "Iterate keeping the last three terms. O(n) time, O(1) space.",
            "n = 0, 1, 2; the largest n.",
            "a correct loop.",
            "the loop with base cases.",
            "all of Mid quickly; may mention matrix exponentiation.",
        ),
    },
]
