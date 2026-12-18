"""Batch 2: the remaining eight Easy problems. See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

TREE_DIAGRAM = """
    def diagram(root):
        return draw_tree(root)
"""

PROBLEMS = [
    {
        "slug": "cb-merge-two-sorted-linked-lists",
        "title": "Merge Two Sorted Linked Lists",
        "text": "Given the heads of two singly linked lists, each sorted in non-decreasing order, merge them into one "
                "sorted list by relinking their nodes, and return the head of the merged list.",
        "signature": "mergeLists(list1: head node of a sorted linked list, list2: head node of a sorted linked list) "
                     "-> head node of the merged list",
        "constraints": ["The examples write a linked list as its values from head to tail",
                        "Each list has between 0 and 50 nodes", "-100 <= node value <= 100",
                        "Both lists are sorted in non-decreasing order"],
        "examples": [
            {"input": {"list1": [1, 2, 4], "list2": [1, 3, 4]},
             "explanation": "Taking the smaller front value each time gives 1, 1, 2, 3, 4, 4."},
            {"input": {"list1": [], "list2": [0]}, "explanation": "The first list is empty, so the result is the second."},
        ],
        "compare": "exact",
        "solve": """
            def solve(list1, list2):
                merged = []
                i = j = 0
                while i < len(list1) and j < len(list2):
                    if list1[i] <= list2[j]:
                        merged.append(list1[i])
                        i += 1
                    else:
                        merged.append(list2[j])
                        j += 1
                return merged + list1[i:] + list2[j:]
        """,
        "brute": """
            def solve(list1, list2):
                return sorted(list1 + list2)
        """,
        "random_input": """
            def random_input(rng):
                return {'list1': sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 6))),
                        'list2': sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 6)))}
        """,
        "brief": make_brief(
            "cb-merge-two-sorted-linked-lists", "Merge Two Sorted Linked Lists",
            "Can the candidate merge two sorted sequences with pointers, splicing existing nodes instead of "
            "copying, and handle the leftover tail and empty inputs cleanly.",
            ["**Compares the two front nodes and links the smaller one**, advancing only that list.",
             "**Uses a dummy head** (or careful first-node handling) to avoid special cases.",
             "**Attaches the remaining tail in one step** once one list runs out.",
             "**States O(n + m) time and O(1) extra space** (iterative), and knows the recursive version uses "
             "O(n + m) stack."],
            "collects all values and sorts them, ignoring that the inputs are sorted; loses nodes; mishandles an "
            "empty list.",
            "a correct iterative or recursive merge with complexity stated.",
            "a clean iterative merge with a dummy head, the tail attached at once, and both empty cases traced.",
            "Collect all values, sort, rebuild: O((n + m) log(n + m)).",
            "Walk both lists with a dummy head, linking the smaller front node each step, then attach the "
            "remainder. O(n + m) time, O(1) extra space.",
            "One or both lists empty; equal values in both lists; one list entirely smaller than the other.",
            "a correct merge, possibly recursive.",
            "the iterative merge with a dummy head unaided.",
            "all of Mid, plus how it extends to merging k lists (heap or pairwise merging).",
        ),
    },
    {
        "slug": "cb-roman-to-integer",
        "title": "Roman Numeral Value",
        "text": "Given a Roman numeral, return its value. The symbols are I = 1, V = 5, X = 10, L = 50, C = 100, "
                "D = 500 and M = 1000. Symbols are written from largest to smallest and added together, except that "
                "a smaller symbol written directly before a larger one is subtracted from it. Only six such pairs "
                "are used: IV = 4, IX = 9, XL = 40, XC = 90, CD = 400 and CM = 900.",
        "signature": "romanToInteger(numeral: string) -> integer",
        "constraints": ["1 <= numeral.length <= 15", "numeral is a valid Roman numeral for a value from 1 to 3999"],
        "examples": [
            {"input": {"numeral": "LVIII"}, "explanation": "L = 50, V = 5 and III = 3."},
            {"input": {"numeral": "MCMXCIV"}, "explanation": "M = 1000, CM = 900, XC = 90 and IV = 4."},
        ],
        "compare": "exact",
        "solve": """
            def solve(numeral):
                values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
                total = 0
                for i, symbol in enumerate(numeral):
                    if i + 1 < len(numeral) and values[symbol] < values[numeral[i + 1]]:
                        total -= values[symbol]
                    else:
                        total += values[symbol]
                return total
        """,
        "brute": """
            def solve(numeral):
                # write every value from 1 to 3999 as a numeral and find the one that matches
                parts = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'),
                         (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
                for value in range(1, 4000):
                    remaining, written = value, ''
                    for amount, symbols in parts:
                        while remaining >= amount:
                            written += symbols
                            remaining -= amount
                    if written == numeral:
                        return value
        """,
        "random_input": """
            def random_input(rng):
                parts = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'),
                         (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
                remaining, written = rng.randint(1, 3999), ''
                for amount, symbols in parts:
                    while remaining >= amount:
                        written += symbols
                        remaining -= amount
                return {'numeral': written}
        """,
        "brief": make_brief(
            "cb-roman-to-integer", "Roman Numeral Value",
            "Can the candidate turn a set of written rules into a simple scan, spotting that the subtractive rule "
            "is just 'a symbol smaller than the next one counts as negative'.",
            ["**Maps symbols to values** with a lookup table.",
             "**Handles subtraction with a one-symbol lookahead** (or a right-to-left scan), instead of "
             "hard-coding every pair as a special case.",
             "**Traces MCMXCIV correctly.**",
             "**States O(n) time and O(1) space.**"],
            "adds every symbol's value, ignoring subtraction; or special-cases pairs in a way that double-counts.",
            "a correct scan with lookahead or explicit pair handling, complexity stated.",
            "the lookahead (or right-to-left) rule explained in one sentence, traced on both examples.",
            "Match the six two-letter pairs first, then single symbols, scanning left to right: O(n).",
            "One pass: subtract a symbol's value when the next symbol is larger, else add it. O(n) time, O(1) "
            "space.",
            "A single symbol; a numeral made only of subtractive pairs; the largest value (MMMCMXCIX).",
            "a correct solution, pair-matching is fine.",
            "the lookahead rule unaided.",
            "all of Mid quickly; may discuss validating input or the reverse conversion.",
        ),
    },
    {
        "slug": "cb-contains-duplicate-ii",
        "title": "Nearby Duplicate Values",
        "text": "Given a list of integers nums and an integer k, return true if two different positions i and j hold "
                "the same value and are at most k apart (|i - j| <= k), and false otherwise.",
        "signature": "hasNearbyDuplicate(nums: list of integers, k: integer) -> boolean",
        "constraints": ["1 <= nums.length <= 10^5", "-10^9 <= nums[i] <= 10^9", "0 <= k <= 10^5"],
        "examples": [
            {"input": {"nums": [1, 2, 3, 1], "k": 3},
             "explanation": "The two 1s are at indices 0 and 3, which are 3 apart."},
            {"input": {"nums": [1, 2, 3, 1, 2, 3], "k": 2},
             "explanation": "Every pair of equal values is 3 positions apart, more than 2."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, k):
                last_seen = {}
                for i, value in enumerate(nums):
                    if value in last_seen and i - last_seen[value] <= k:
                        return True
                    last_seen[value] = i
                return False
        """,
        "brute": """
            def solve(nums, k):
                for i in range(len(nums)):
                    for j in range(i + 1, len(nums)):
                        if nums[i] == nums[j] and j - i <= k:
                            return True
                return False
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 4) for _ in range(rng.randint(1, 8))], 'k': rng.randint(0, 4)}
        """,
        "brief": make_brief(
            "cb-contains-duplicate-ii", "Nearby Duplicate Values",
            "Can the candidate keep only the information that matters within a distance k: either each value's "
            "last index, or a sliding window of the last k values.",
            ["**Keeps each value's most recent index** in a map and checks the distance, or keeps a set of the last "
             "k values and evicts as the window slides.",
             "**Explains why only the most recent index matters** (an older one is farther away).",
             "**States O(n) time and O(min(n, k)) space** for the window version.",
             "**Handles k = 0** (always false) and repeated values."],
            "the O(n^2) pair check only; or checks only adjacent elements.",
            "a correct map or window solution with complexity stated.",
            "the sliding-window set with eviction, the k = 0 case, and the space bound explained.",
            "Check every pair within distance k: O(n * k) or O(n^2).",
            "One pass with a map of value to last index (or a set holding the last k values). O(n) time.",
            "k = 0; k larger than the list; equal values exactly k apart (true) or k + 1 apart (false).",
            "a correct hash-map solution.",
            "the hash map or window unaided, with edge cases.",
            "all of Mid, with the O(k) window and the follow-up of values within a tolerance (buckets or a "
            "sorted set).",
        ),
    },
    {
        "slug": "cb-buy-and-sell-crypto",
        "title": "Best Single Trade",
        "text": "prices[i] is a stock's price on day i. Choose one day to buy and a later day to sell. Return the "
                "largest profit you can make, or 0 if no trade makes a profit.",
        "signature": "maxProfit(prices: list of integers) -> integer",
        "constraints": ["1 <= prices.length <= 10^5", "0 <= prices[i] <= 10^4"],
        "examples": [
            {"input": {"prices": [7, 1, 5, 3, 6, 4]},
             "explanation": "Buy at 1 on day 1 and sell at 6 on day 4 for a profit of 5."},
            {"input": {"prices": [7, 6, 4, 3, 1]},
             "explanation": "The price only falls, so no trade makes a profit."},
        ],
        "compare": "exact",
        "solve": """
            def solve(prices):
                lowest = prices[0]
                best = 0
                for price in prices:
                    lowest = min(lowest, price)
                    best = max(best, price - lowest)
                return best
        """,
        "brute": """
            def solve(prices):
                best = 0
                for buy in range(len(prices)):
                    for sell in range(buy + 1, len(prices)):
                        best = max(best, prices[sell] - prices[buy])
                return best
        """,
        "random_input": """
            def random_input(rng):
                return {'prices': [rng.randint(0, 12) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-buy-and-sell-crypto", "Best Single Trade",
            "Can the candidate see that the best sale on each day uses the lowest price seen so far, collapsing a "
            "pairwise search into one pass.",
            ["**Tracks the minimum price so far** and the best profit, in one pass.",
             "**Explains why** the best buy for a given sell day is the cheapest earlier day.",
             "**Returns 0 when prices only fall**, never a negative profit.",
             "**States O(n) time and O(1) space.**"],
            "takes the overall minimum and maximum regardless of order; or allows selling before buying.",
            "the one-pass minimum tracker with complexity stated.",
            "the one-pass solution with the reason it's correct, edge cases, and a connection to maximum subarray "
            "on daily differences.",
            "Try every buy and later sell day: O(n^2).",
            "One pass keeping the lowest price so far and the best profit. O(n) time, O(1) space.",
            "One day (0); falling prices (0); the minimum appearing after the maximum.",
            "the one-pass solution, perhaps after the brute force.",
            "the one-pass solution unaided with the reasoning.",
            "all of Mid, plus the variants (many trades, a cooldown, or k trades) and how the approach changes.",
        ),
    },
    {
        "slug": "cb-validate-parentheses",
        "title": "Balanced Brackets",
        "text": "Given a string made only of the characters ( ) [ ] { }, return true if it is valid and false "
                "otherwise. It is valid when every opening bracket is closed by a bracket of the same type, the "
                "most recently opened bracket is always the first to close, and every closing bracket has a "
                "matching opening bracket.",
        "signature": "isValid(s: string) -> boolean",
        "constraints": ["1 <= s.length <= 10^4", "s contains only the characters ( ) [ ] { }"],
        "examples": [
            {"input": {"s": "([]{})"}, "explanation": "[ ] and { } close inside ( ), each by its own type."},
            {"input": {"s": "([)]"}, "explanation": "The ) arrives while [ is the most recently opened bracket."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                pairs = {')': '(', ']': '[', '}': '{'}
                stack = []
                for character in s:
                    if character in pairs:
                        if not stack or stack.pop() != pairs[character]:
                            return False
                    else:
                        stack.append(character)
                return not stack
        """,
        "brute": """
            def solve(s):
                previous = None
                while previous != s:
                    previous = s
                    s = s.replace('()', '').replace('[]', '').replace('{}', '')
                return s == ''
        """,
        "random_input": """
            def random_input(rng):
                if rng.random() < 0.5:
                    return {'s': ''.join(rng.choice('()[]{}') for _ in range(rng.randint(1, 8)))}
                # build a valid string, then maybe change one character
                def build(depth):
                    out = ''
                    for _ in range(rng.randint(1, 2)):
                        opening, closing = rng.choice(('()', '[]', '{}'))
                        inner = build(depth - 1) if depth > 0 and rng.random() < 0.5 else ''
                        out += opening + inner + closing
                    return out
                s = build(2)
                if rng.random() < 0.5:
                    i = rng.randrange(len(s))
                    s = s[:i] + rng.choice('()[]{}') + s[i + 1:]
                return {'s': s}
        """,
        "brief": make_brief(
            "cb-validate-parentheses", "Balanced Brackets",
            "Can the candidate recognize last-opened-first-closed as a stack, and cover the ways a string can "
            "fail.",
            ["**Pushes openers and pops on closers**, checking the popped bracket matches the closer's type.",
             "**Covers all three failures:** a closer with an empty stack, a mismatched type, and openers left "
             "over at the end.",
             "**Explains why a counter per type is not enough** (it accepts '([)]').",
             "**States O(n) time and O(n) space.**"],
            "counts openers and closers per type, accepting '([)]'; forgets leftover openers.",
            "a correct stack solution with complexity stated.",
            "the stack solution, all three failure cases named, and the counter counterexample explained.",
            "Repeatedly delete adjacent matching pairs until nothing changes: O(n^2).",
            "One pass with a stack of open brackets. O(n) time, O(n) space.",
            "Only closers (')'); only openers ('(('); odd length; interleaved types ('([)]').",
            "a correct stack solution.",
            "the stack solution unaided with all failure cases.",
            "all of Mid quickly, and can extend it (other bracket types, reporting the error position).",
        ),
    },
    {
        "slug": "cb-binary-tree-diameter",
        "title": "Longest Path in a Binary Tree",
        "text": "Given the root of a binary tree, return its diameter: the number of edges on the longest path between "
                "any two nodes. The path does not have to pass through the root.",
        "signature": "diameter(root: root node of a binary tree) -> integer",
        "constraints": ["The examples write the tree in level order, with null for a missing child",
                        "The tree has between 1 and 10^4 nodes", "-100 <= node value <= 100"],
        "examples": [
            {"input": {"root": [1, 2, 3, 4, 5]}, "explanation": "The path 4, 2, 1, 3 has 3 edges."},
            {"input": {"root": [1, 2]}, "explanation": "The only path, 1 to 2, has 1 edge."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": """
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

            def solve(root):
                tree = build(root)
                best = 0
                depth = {}
                stack = [(tree, False)]
                while stack:
                    node, done = stack.pop()
                    if node is None:
                        continue
                    if not done:
                        stack.append((node, True))
                        stack.append((node[1], False))
                        stack.append((node[2], False))
                        continue
                    left = depth[id(node[1])] if node[1] is not None else 0
                    right = depth[id(node[2])] if node[2] is not None else 0
                    best = max(best, left + right)
                    depth[id(node)] = 1 + max(left, right)
                return best
        """,
        "brute": """
            def solve(root):
                # positions of present nodes and an undirected edge list, then BFS from every node
                if not root or root[0] is None:
                    return 0
                present = [0]
                edges = {0: []}
                slot, k = 1, 0
                while k < len(present) and slot < len(root):
                    for _ in range(2):
                        if slot < len(root) and root[slot] is not None:
                            edges[slot] = [present[k]]
                            edges[present[k]].append(slot)
                            present.append(slot)
                        slot += 1
                    k += 1
                best = 0
                for start in present:
                    distance = {start: 0}
                    queue = [start]
                    for node in queue:
                        for neighbor in edges[node]:
                            if neighbor not in distance:
                                distance[neighbor] = distance[node] + 1
                                queue.append(neighbor)
                    best = max(best, max(distance.values()))
                return best
        """,
        "random_input": """
            def random_input(rng):
                def grow(depth):
                    if depth == 0 or rng.random() < 0.3:
                        return None
                    return [rng.randint(-9, 9), grow(depth - 1), grow(depth - 1)]
                tree = None
                while tree is None:
                    tree = grow(rng.randint(1, 6))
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
            "cb-binary-tree-diameter", "Longest Path in a Binary Tree",
            "Can the candidate compute a global answer from a post-order traversal: each node returns its height "
            "while updating the best path that bends at it.",
            ["**Sees that the longest path bends at some node** and equals that node's left height plus right "
             "height.",
             "**Returns height while updating a running maximum**, so each node is visited once.",
             "**Counts edges, not nodes**, consistently.",
             "**States O(n) time and O(h) space**, and notes recursion depth on a long chain."],
            "returns left height + right height at the root only; counts nodes instead of edges.",
            "a correct post-order solution with complexity, possibly after fixing an off-by-one.",
            "the one-pass height-and-maximum solution explained clearly, with the edge-counting convention and "
            "deep-tree stack depth discussed.",
            "For every node, compute both subtree heights separately: O(n^2) worst case.",
            "Post-order DFS returning height and updating the best left + right sum. O(n) time, O(h) space.",
            "A single node (0); a chain (n - 1); the longest path entirely inside one subtree.",
            "a correct solution, possibly the O(n^2) version with clear reasoning.",
            "the O(n) post-order solution unaided.",
            "all of Mid quickly, and can generalize (weighted edges, n-ary trees, returning the path itself).",
        ),
    },
    {
        "slug": "cb-is-palindrome",
        "title": "Palindrome After Cleanup",
        "text": "Given a string s, convert every uppercase letter to lowercase and remove every character that is not "
                "a letter or a digit. Return true if what remains reads the same forward and backward, and false "
                "otherwise.",
        "signature": "isCleanPalindrome(s: string) -> boolean",
        "constraints": ["1 <= s.length <= 2 * 10^5", "s contains only printable ASCII characters"],
        "examples": [
            {"input": {"s": "A man, a plan, a canal: Panama"},
             "explanation": "It becomes amanaplanacanalpanama, which reads the same both ways."},
            {"input": {"s": "race a car"}, "explanation": "It becomes raceacar, which does not."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                left, right = 0, len(s) - 1
                while left < right:
                    if not s[left].isalnum():
                        left += 1
                    elif not s[right].isalnum():
                        right -= 1
                    else:
                        if s[left].lower() != s[right].lower():
                            return False
                        left += 1
                        right -= 1
                return True
        """,
        "brute": """
            def solve(s):
                cleaned = [character.lower() for character in s if character.isalnum()]
                return cleaned == cleaned[::-1]
        """,
        "random_input": """
            def random_input(rng):
                core = ''.join(rng.choice('abAB1') for _ in range(rng.randint(0, 4)))
                text = core + rng.choice(['', 'a', 'B']) + core[::-1]
                if rng.random() < 0.4:
                    text = ''.join(rng.choice('abAB1') for _ in range(rng.randint(1, 8)))
                noisy = ''.join(character + (rng.choice(' ,.:!') if rng.random() < 0.3 else '') for character in text)
                return {'s': noisy or ' '}
        """,
        "brief": make_brief(
            "cb-is-palindrome", "Palindrome After Cleanup",
            "Can the candidate compare from both ends with two pointers while skipping characters, avoiding a "
            "cleaned copy of the string.",
            ["**Two pointers moving inward**, skipping non-alphanumeric characters on each side.",
             "**Compares case-insensitively.**",
             "**States O(n) time and O(1) extra space**, versus O(n) space for building a cleaned copy.",
             "**Handles a string with no letters or digits** (true)."],
            "reverses the raw string without cleaning; or doesn't lowercase.",
            "builds a cleaned string and compares it with its reverse, complexity stated.",
            "the two-pointer, O(1)-space version with skipping logic that can't run past the other pointer.",
            "Build the cleaned lowercase string and compare with its reverse: O(n) time, O(n) space.",
            "Two pointers from both ends, skipping non-alphanumerics, comparing lowercase. O(n) time, O(1) space.",
            "Only punctuation or spaces (true); a single character; digits mixed with letters.",
            "either approach, correct.",
            "the two-pointer approach unaided.",
            "all of Mid quickly; may discuss Unicode letters.",
        ),
    },
    {
        "slug": "cb-valid-palindrome-ii",
        "title": "Palindrome With One Deletion",
        "text": "Given a string s, return true if s can become a palindrome by deleting at most one character, and "
                "false otherwise.",
        "signature": "almostPalindrome(s: string) -> boolean",
        "constraints": ["1 <= s.length <= 10^5", "s contains only lowercase English letters"],
        "examples": [
            {"input": {"s": "abca"}, "explanation": "Deleting the c leaves aba, a palindrome."},
            {"input": {"s": "abc"}, "explanation": "No single deletion leaves a palindrome, and abc isn't one."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                def is_palindrome(left, right):
                    while left < right:
                        if s[left] != s[right]:
                            return False
                        left += 1
                        right -= 1
                    return True

                left, right = 0, len(s) - 1
                while left < right:
                    if s[left] != s[right]:
                        return is_palindrome(left + 1, right) or is_palindrome(left, right - 1)
                    left += 1
                    right -= 1
                return True
        """,
        "brute": """
            def solve(s):
                if s == s[::-1]:
                    return True
                for i in range(len(s)):
                    rest = s[:i] + s[i + 1:]
                    if rest == rest[::-1]:
                        return True
                return False
        """,
        "random_input": """
            def random_input(rng):
                half = ''.join(rng.choice('abc') for _ in range(rng.randint(0, 4)))
                s = half + rng.choice(['', 'a', 'b']) + half[::-1]
                for _ in range(rng.randint(0, 2)):
                    i = rng.randint(0, len(s))
                    s = s[:i] + rng.choice('abc') + s[i:]
                return {'s': s or 'a'}
        """,
        "brief": make_brief(
            "cb-valid-palindrome-ii", "Palindrome With One Deletion",
            "Can the candidate extend the two-pointer palindrome check with a single branch at the first mismatch, "
            "instead of trying every deletion.",
            ["**Moves two pointers inward until the first mismatch**, then checks the two remaining options "
             "(skip left or skip right).",
             "**Explains why only those two options matter.**",
             "**States O(n) time and O(1) space.**",
             "**Doesn't over-branch** (only one deletion is allowed, so no recursion beyond one level)."],
            "tries every deletion with a full palindrome check (O(n^2)) and stops there; or skips only one side at "
            "the mismatch.",
            "the single-mismatch branch, correct, with complexity.",
            "the branch with a clear argument for why it suffices, clean helper, and traced examples.",
            "Try deleting each character and test the rest: O(n^2).",
            "Two pointers; at the first mismatch return whether s[l+1..r] or s[l..r-1] is a palindrome. O(n) "
            "time, O(1) space.",
            "Already a palindrome (true); the mismatch where only one of the two skips works ('abca' vs "
            "'acba'); two characters.",
            "a correct solution, even the O(n^2) one with clear reasoning.",
            "the O(n) branch unaided.",
            "all of Mid, and can generalize to k deletions (recursion with a budget, or DP).",
        ),
    },
]
