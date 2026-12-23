"""Batch 5: the last eleven Medium problems. See write_batch.py for the shape."""
import textwrap

from authoring.batches.briefs import make_brief


def joined(*parts):
    """Code pieces written at different indents, as one dedented source."""
    return "\n\n".join(textwrap.dedent(part).strip() for part in parts)

TREE_DIAGRAM = """
    def diagram(root):
        return draw_tree(root)
"""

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

RANDOM_TREE = """
    def random_input(rng):
        def grow(depth):
            if depth == 0 or rng.random() < 0.3:
                return None
            return [rng.randint(0, 9), grow(depth - 1), grow(depth - 1)]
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
"""

PROBLEMS = [
    {
        "slug": "cb-spiral-matrix",
        "title": "Spiral Order of a Matrix",
        "text": "Given a matrix, return all of its values in spiral order: start at the top-left value, go right "
                "along the top row, down the right column, left along the bottom row and up the left column, then "
                "repeat the same on the remaining inner rectangle until every value has been taken.",
        "signature": "spiralOrder(matrix: list of lists of integers) -> list of integers",
        "constraints": ["1 <= rows, columns <= 10", "-100 <= matrix[r][c] <= 100"],
        "examples": [
            {"input": {"matrix": [[1, 2, 3], [4, 5, 6], [7, 8, 9]]},
             "explanation": "The outer ring gives 1, 2, 3, 6, 9, 8, 7, 4, and the center 5 comes last."},
            {"input": {"matrix": [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]},
             "explanation": "The outer ring ends at 5, then the inner row gives 6 and 7."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(matrix):
                return draw_grid(matrix)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(matrix):
                top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
                order = []
                while top <= bottom and left <= right:
                    for c in range(left, right + 1):
                        order.append(matrix[top][c])
                    for r in range(top + 1, bottom + 1):
                        order.append(matrix[r][right])
                    if top < bottom:
                        for c in range(right - 1, left - 1, -1):
                            order.append(matrix[bottom][c])
                    if left < right:
                        for r in range(bottom - 1, top, -1):
                            order.append(matrix[r][left])
                    top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
                return order
        """,
        "brute": """
            def solve(matrix):
                # walk, turning right whenever the next cell is outside or already taken
                rows, columns = len(matrix), len(matrix[0])
                taken = set()
                directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
                r = c = d = 0
                order = []
                for _ in range(rows * columns):
                    order.append(matrix[r][c])
                    taken.add((r, c))
                    nr, nc = r + directions[d][0], c + directions[d][1]
                    if not (0 <= nr < rows and 0 <= nc < columns) or (nr, nc) in taken:
                        d = (d + 1) % 4
                        nr, nc = r + directions[d][0], c + directions[d][1]
                    r, c = nr, nc
                return order
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 5), rng.randint(1, 5)
                return {'matrix': [[rng.randint(-9, 9) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-spiral-matrix", "Spiral Order of a Matrix",
            "Can the candidate manage shrinking boundaries carefully, especially when the remaining rectangle is a "
            "single row or column.",
            ["**Keeps four boundaries** (top, bottom, left, right) and shrinks them after each side.",
             "**Guards the bottom-row and left-column passes** so a single remaining row or column isn't read "
             "twice.",
             "**Or simulates with a direction vector and a visited set**, turning when blocked.",
             "**States O(rows x columns) time**, O(1) extra space for the boundary version."],
            "reads some values twice or skips them on non-square matrices; infinite loops.",
            "a correct boundary or simulation solution, tested on a non-square matrix.",
            "the boundary solution with both guards explained and traced on a single row and a single column.",
            "Simulate the walk with a visited set, turning right when blocked: O(rows x columns) time and space.",
            "Peel layers with four shrinking boundaries. O(rows x columns) time, O(1) extra space.",
            "One row; one column; a 1 x 1 matrix; wide and tall rectangles.",
            "a correct simulation, possibly after fixing duplicates.",
            "the boundary solution unaided with guards.",
            "all of Mid, cleanly, with the guards justified.",
        ),
    },
    {
        "slug": "cb-longest-substring-without-duplicates",
        "title": "Longest Run of Distinct Characters",
        "text": "Given a string s, return the length of the longest substring (a contiguous run of characters) in "
                "which no character appears more than once.",
        "signature": "longestDistinctRun(s: string) -> integer",
        "constraints": ["0 <= s.length <= 5 * 10^4", "s contains English letters, digits, symbols and spaces"],
        "examples": [
            {"input": {"s": "abcabcbb"}, "explanation": "abc is the longest run with no repeated character."},
            {"input": {"s": "pwwkew"},
             "explanation": "wke has length 3; pwke has no repeats but isn't contiguous."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                last = {}
                start = best = 0
                for i, character in enumerate(s):
                    if character in last and last[character] >= start:
                        start = last[character] + 1
                    last[character] = i
                    best = max(best, i - start + 1)
                return best
        """,
        "brute": """
            def solve(s):
                best = 0
                for i in range(len(s)):
                    for j in range(i, len(s)):
                        if len(set(s[i:j + 1])) == j - i + 1:
                            best = max(best, j - i + 1)
                return best
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('abc d') for _ in range(rng.randint(0, 9)))}
        """,
        "brief": make_brief(
            "cb-longest-substring-without-duplicates", "Longest Run of Distinct Characters",
            "Can the candidate maintain a sliding window with an invariant (no repeats inside) and move its left "
            "edge by jumping, not one step at a time.",
            ["**Keeps a window of distinct characters** and grows it to the right.",
             "**On a repeat, moves the left edge past the earlier occurrence**, ignoring stale indices from before "
             "the window (the >= start check).",
             "**States O(n) time** and O(min(n, alphabet)) space.",
             "**Handles the empty string and all-same characters.**"],
            "checks every substring (O(n^3)); resets the window to the repeat's position instead of after it; "
            "lets the left edge move backwards.",
            "a correct sliding window with a set (O(n) amortized), complexity stated.",
            "the last-index map that jumps the left edge, with the stale-index check explained.",
            "Check every substring for distinct characters: O(n^2) to O(n^3).",
            "Sliding window with a map of each character's last index; jump the left edge on repeats. O(n).",
            "Empty string (0); all one character (1); all distinct (n); a repeat far before the window.",
            "a sliding window with a set, possibly after hints.",
            "the window unaided with the stale-index case.",
            "all of Mid quickly, and variants (at most k distinct).",
        ),
    },
    {
        "slug": "cb-permutation-string",
        "title": "Rearrangement Inside a String",
        "text": "Given strings s1 and s2, return true if some contiguous substring of s2 is a rearrangement of s1 (it "
                "has the same letters as s1, each the same number of times), and false otherwise.",
        "signature": "containsRearrangement(s1: string, s2: string) -> boolean",
        "constraints": ["1 <= s1.length, s2.length <= 10^4", "s1 and s2 contain only lowercase English letters"],
        "examples": [
            {"input": {"s1": "ab", "s2": "eidbaooo"}, "explanation": "The substring ba is a rearrangement of ab."},
            {"input": {"s1": "ab", "s2": "eidboaoo"}, "explanation": "No two adjacent letters of s2 are a and b."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s1, s2):
                size = len(s1)
                if size > len(s2):
                    return False
                need = [0] * 26
                window = [0] * 26
                for character in s1:
                    need[ord(character) - 97] += 1
                for i, character in enumerate(s2):
                    window[ord(character) - 97] += 1
                    if i >= size:
                        window[ord(s2[i - size]) - 97] -= 1
                    if window == need:
                        return True
                return False
        """,
        "brute": """
            def solve(s1, s2):
                target = sorted(s1)
                return any(sorted(s2[i:i + len(s1)]) == target for i in range(len(s2) - len(s1) + 1))
        """,
        "random_input": """
            def random_input(rng):
                return {'s1': ''.join(rng.choice('abc') for _ in range(rng.randint(1, 3))),
                        's2': ''.join(rng.choice('abc') for _ in range(rng.randint(1, 8)))}
        """,
        "brief": make_brief(
            "cb-permutation-string", "Rearrangement Inside a String",
            "Can the candidate use a fixed-size sliding window with letter counts, updating the counts in O(1) as "
            "the window moves.",
            ["**Fixes the window size to len(s1)** and compares letter counts.",
             "**Updates counts incrementally** (add the entering letter, remove the leaving one).",
             "**Compares in O(26) per step**, or tracks a 'matches' counter for O(1).",
             "**States O(n) time and O(1) space**, and handles s1 longer than s2."],
            "generates all permutations of s1; sorts every window without noting the cost; variable-size windows "
            "that miscount.",
            "a fixed window with count arrays, correct, complexity stated.",
            "the fixed window with the matches counter (O(1) per step) and edge cases.",
            "Sort each window of length len(s1) and compare: O(n x m log m).",
            "Fixed-size sliding window with two 26-count arrays. O(26 x n) or O(n) with a matches counter.",
            "s1 longer than s2 (false); s1 of length 1; the match at the very start or end.",
            "the sliding window with counts after a hint.",
            "the window unaided.",
            "all of Mid with the O(1) matches counter and the 'find all positions' variant.",
        ),
    },
    {
        "slug": "cb-daily-temperatures",
        "title": "Days Until a Warmer Day",
        "text": "temperatures[i] is the temperature on day i. Return a list where position i holds the number of "
                "days after day i until a strictly warmer temperature, or 0 if no later day is warmer.",
        "signature": "daysUntilWarmer(temperatures: list of integers) -> list of integers",
        "constraints": ["1 <= temperatures.length <= 10^5", "30 <= temperatures[i] <= 100"],
        "examples": [
            {"input": {"temperatures": [73, 74, 75, 71, 69, 72, 76, 73]},
             "explanation": "Day 2's 75 waits 4 days for the 76; the last two days never see a warmer one."},
            {"input": {"temperatures": [30, 40, 50, 60]},
             "explanation": "Each day is followed by a warmer one, except the last."},
        ],
        "compare": "exact",
        "solve": """
            def solve(temperatures):
                answer = [0] * len(temperatures)
                waiting = []
                for day, temperature in enumerate(temperatures):
                    while waiting and temperatures[waiting[-1]] < temperature:
                        earlier = waiting.pop()
                        answer[earlier] = day - earlier
                    waiting.append(day)
                return answer
        """,
        "brute": """
            def solve(temperatures):
                answer = []
                for i, t in enumerate(temperatures):
                    wait = 0
                    for j in range(i + 1, len(temperatures)):
                        if temperatures[j] > t:
                            wait = j - i
                            break
                    answer.append(wait)
                return answer
        """,
        "random_input": """
            def random_input(rng):
                return {'temperatures': [rng.randint(30, 36) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-daily-temperatures", "Days Until a Warmer Day",
            "Can the candidate recognize the 'next greater element' pattern and solve it with a monotonic stack "
            "of days still waiting.",
            ["**Keeps a stack of indices with decreasing temperatures** still waiting for a warmer day.",
             "**Pops and answers every waiting day colder than today**, then pushes today.",
             "**Explains why it's O(n)**: each index is pushed and popped once.",
             "**Uses strict comparison** so equal temperatures keep waiting."],
            "the O(n^2) scan only; a stack holding values instead of indices so distances are lost; non-strict "
            "comparison.",
            "a correct monotonic stack, complexity stated.",
            "the stack with the amortized O(n) argument and the strictness edge case.",
            "For each day scan forward for a warmer one: O(n^2).",
            "Monotonic decreasing stack of indices. O(n) time, O(n) space.",
            "Strictly decreasing temperatures (all 0); equal temperatures; a single day.",
            "a monotonic stack after the brute force and a hint.",
            "the stack unaided with the amortized argument.",
            "all of Mid, and the backwards-scan alternative using answers already computed.",
        ),
    },
    {
        "slug": "cb-evaluate-reverse-polish-notation",
        "title": "Evaluate a Postfix Expression",
        "text": "tokens is an arithmetic expression in postfix order: each operator comes after its two operands, so "
                "[\"2\", \"1\", \"+\"] means 2 + 1. The operators are +, -, * and /, and every other token is an "
                "integer. Division between two integers drops the fractional part, rounding toward zero. The "
                "expression is valid. Return its value.",
        "signature": "evaluatePostfix(tokens: list of strings) -> integer",
        "constraints": ["1 <= tokens.length <= 10^4",
                        "Each token is +, -, *, / or an integer between -200 and 200",
                        "No division by zero, and every intermediate value fits in a 32-bit integer"],
        "examples": [
            {"input": {"tokens": ["2", "1", "+", "3", "*"]}, "explanation": "(2 + 1) * 3 = 9."},
            {"input": {"tokens": ["4", "13", "5", "/", "+"]},
             "explanation": "13 / 5 rounds toward zero to 2, and 4 + 2 = 6."},
        ],
        "compare": "exact",
        "solve": """
            def solve(tokens):
                stack = []
                for token in tokens:
                    if token in ('+', '-', '*', '/'):
                        right = stack.pop()
                        left = stack.pop()
                        if token == '+':
                            stack.append(left + right)
                        elif token == '-':
                            stack.append(left - right)
                        elif token == '*':
                            stack.append(left * right)
                        else:
                            quotient = abs(left) // abs(right)
                            stack.append(quotient if (left >= 0) == (right > 0) else -quotient)
                    else:
                        stack.append(int(token))
                return stack[0]
        """,
        "brute": """
            def solve(tokens):
                # read the expression from the end: the last token is the root operator
                position = [len(tokens) - 1]
                def evaluate():
                    token = tokens[position[0]]
                    position[0] -= 1
                    if token not in ('+', '-', '*', '/'):
                        return int(token)
                    right = evaluate()
                    left = evaluate()
                    if token == '+':
                        return left + right
                    if token == '-':
                        return left - right
                    if token == '*':
                        return left * right
                    sign = -1 if (left < 0) != (right < 0) else 1
                    return sign * (abs(left) // abs(right))
                return evaluate()
        """,
        "random_input": """
            def random_input(rng):
                def build(depth):
                    if depth == 0 or rng.random() < 0.35:
                        value = rng.randint(-9, 9)
                        return [str(value)], value
                    left_tokens, left = build(depth - 1)
                    right_tokens, right = build(depth - 1)
                    operator = rng.choice('+-*/')
                    if operator == '/' and right == 0:
                        operator = '+'
                    if operator == '+':
                        value = left + right
                    elif operator == '-':
                        value = left - right
                    elif operator == '*':
                        value = left * right
                    else:
                        value = (abs(left) // abs(right)) * (-1 if (left < 0) != (right < 0) else 1)
                    return left_tokens + right_tokens + [operator], value
                return {'tokens': build(rng.randint(0, 3))[0]}
        """,
        "brief": make_brief(
            "cb-evaluate-reverse-polish-notation", "Evaluate a Postfix Expression",
            "Can the candidate evaluate postfix with a stack, keep operand order straight for - and /, and "
            "implement truncation toward zero correctly in their language.",
            ["**Pushes numbers and applies each operator to the top two**, pushing the result.",
             "**Pops the right operand first** so subtraction and division use the right order.",
             "**Truncates toward zero**, aware that floor division differs for negatives in some languages "
             "(Python's //).",
             "**States O(n) time and O(n) space.**"],
            "evaluates left to right like infix; swaps operands; floor division giving -2 instead of -1 for "
            "-3 / 2.",
            "a correct stack evaluator with complexity.",
            "the stack evaluator with operand order and truncation explained and tested on a negative division.",
            "Recursively evaluate from the last token (the root operator).",
            "One pass with an operand stack. O(n) time, O(n) space.",
            "A single number; negative numbers as tokens ('-3' is a number, '-' an operator); division of "
            "negatives.",
            "a working stack evaluator.",
            "the evaluator unaided with truncation right.",
            "all of Mid, and how to extend to infix input (shunting-yard).",
        ),
    },
    {
        "slug": "cb-car-fleet",
        "title": "Cars Arriving in Fleets",
        "text": "Cars drive toward a target on a one-lane road where passing is impossible. Car i starts at "
                "position[i] and drives at speed[i]. When a car catches up with a slower car ahead, it slows down "
                "and drives right behind it, and from then on they form one fleet. A car that catches up exactly at "
                "the target joins that fleet. A single car is also a fleet. Return how many fleets arrive at the "
                "target.",
        "signature": "countFleets(target: integer, position: list of integers, speed: list of integers) -> integer",
        "constraints": ["1 <= position.length <= 10^5", "speed.length == position.length",
                        "0 <= position[i] < target <= 10^6, all positions different", "1 <= speed[i] <= 10^6"],
        "examples": [
            {"input": {"target": 12, "position": [10, 8, 0, 5, 3], "speed": [2, 4, 1, 1, 3]},
             "explanation": "The cars from 10 and 8 meet at 12, the car from 0 arrives alone, and the cars from 5 "
                            "and 3 meet at 6 and arrive together."},
            {"input": {"target": 100, "position": [0, 2, 4], "speed": [4, 2, 1]},
             "explanation": "The car from 4 is slowest, and the other two catch it before 100."},
        ],
        "compare": "exact",
        "solve": """
            def solve(target, position, speed):
                fleets = 0
                slowest_ahead = 0.0
                for start, rate in sorted(zip(position, speed), reverse=True):
                    arrival = (target - start) / rate
                    if arrival > slowest_ahead:
                        fleets += 1
                        slowest_ahead = arrival
                return fleets
        """,
        "brute": """
            from math import lcm

            def solve(target, position, speed):
                # simulate in steps of 1 / scale time units, so every position stays a whole number
                scale = 1
                for rate in speed:
                    scale = lcm(scale, rate)
                goal = target * scale
                cars = sorted(([start * scale, rate] for start, rate in zip(position, speed)), reverse=True)
                arrivals = set()
                step = 0
                while cars:
                    step += 1
                    moved = []
                    for car in cars:
                        new = car[0] + car[1]
                        if moved:
                            new = min(new, moved[-1][0])
                        moved.append([min(new, goal), car[1]])
                    cars = []
                    for car in moved:
                        if car[0] == goal:
                            arrivals.add(step)
                        else:
                            cars.append(car)
                return len(arrivals)
        """,
        "random_input": """
            def random_input(rng):
                target = rng.randint(2, 12)
                count = rng.randint(1, min(5, target))
                position = rng.sample(range(target), count)
                return {'target': target, 'position': position, 'speed': [rng.randint(1, 4) for _ in range(count)]}
        """,
        "brief": make_brief(
            "cb-car-fleet", "Cars Arriving in Fleets",
            "Can the candidate reduce a motion problem to arrival times, sort by position, and see that a car "
            "joins a fleet exactly when it would arrive no later than the slowest car ahead of it.",
            ["**Computes each car's unobstructed arrival time** (target - position) / speed.",
             "**Processes cars from closest to the target backwards**, starting a new fleet when a car's arrival "
             "time exceeds the slowest time ahead.",
             "**Explains the catch-up rule**, including catching up exactly at the target.",
             "**States O(n log n) time** for the sort; may use a stack of times."],
            "simulates time step by step; sorts by speed; compares only neighboring cars' speeds.",
            "the sort-and-compare-arrival-times solution, correct, with complexity.",
            "the solution with a clear argument for why only the slowest time ahead matters, and the tie at the "
            "target handled.",
            "Simulate the cars in small time steps until all arrive.",
            "Sort by position descending; count cars whose arrival time is greater than every arrival time ahead. "
            "O(n log n).",
            "One car; equal arrival times (one fleet); a fast car far behind that never catches up.",
            "the arrival-time idea with hints.",
            "the sorted scan unaided.",
            "all of Mid, with the argument and awareness of floating-point (compare with cross-multiplication).",
        ),
    },
    {
        "slug": "cb-level-order-traversal-of-binary-tree",
        "title": "Tree Values by Level",
        "text": "Given the root of a binary tree, return its values level by level: a list per level, from the root's "
                "level down, with each level's values from left to right. Return an empty list for an empty tree.",
        "signature": "levelOrder(root: root node of a binary tree) -> list of lists of integers",
        "constraints": ["The examples write the tree in level order, with null for a missing child",
                        "The tree has between 0 and 2000 nodes", "-1000 <= node value <= 1000"],
        "examples": [
            {"input": {"root": [3, 9, 20, None, None, 15, 7]},
             "explanation": "3 is alone at the top, 9 and 20 are below it, and 15 and 7 are below 20."},
            {"input": {"root": [1, 2, 3, 4, None, None, 5]},
             "explanation": "4 is 2's left child and 5 is 3's right child, so they share the third level."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                tree = build(root)
                levels = []
                level = [tree] if tree else []
                while level:
                    levels.append([node[0] for node in level])
                    level = [child for node in level for child in (node[1], node[2]) if child]
                return levels
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                found = []
                def visit(node, depth):
                    if node is None:
                        return
                    if depth == len(found):
                        found.append([])
                    found[depth].append(node[0])
                    visit(node[1], depth + 1)
                    visit(node[2], depth + 1)
                visit(build(root), 0)
                return found
        """),
        "random_input": RANDOM_TREE,
        "brief": make_brief(
            "cb-level-order-traversal-of-binary-tree", "Tree Values by Level",
            "Can the candidate do a breadth-first traversal and separate the levels, either by processing the "
            "queue one level at a time or by tracking depth.",
            ["**Uses a queue** and processes exactly the current level's size each round.",
             "**Or uses DFS with a depth index** and explains it still yields left-to-right order.",
             "**Handles the empty tree.**",
             "**States O(n) time and O(width) space** for BFS."],
            "a DFS that mixes levels; a single flat list; mishandles null children.",
            "a correct level-by-level BFS with complexity.",
            "BFS with the level-size loop, the DFS alternative, and the space bound by tree width.",
            "DFS with a depth parameter, appending to the list for that depth: O(n).",
            "BFS with a queue, one level per iteration. O(n) time, O(w) space for width w.",
            "Empty tree; a single node; a skewed tree (one node per level).",
            "a correct BFS, maybe with help separating levels.",
            "BFS unaided with levels separated.",
            "all of Mid quickly, plus variants (zigzag order, right side view).",
        ),
    },
    {
        "slug": "cb-valid-binary-search-tree",
        "title": "Check a Binary Search Tree",
        "text": "Given the root of a binary tree, return true if it is a valid binary search tree: for every node, "
                "every value in its left subtree is strictly less than the node's value, and every value in its "
                "right subtree is strictly greater.",
        "signature": "isValidBST(root: root node of a binary tree) -> boolean",
        "constraints": ["The examples write the tree in level order, with null for a missing child",
                        "The tree has between 1 and 10^4 nodes", "-2^31 <= node value <= 2^31 - 1"],
        "examples": [
            {"input": {"root": [2, 1, 3]}, "explanation": "1 is less than 2, and 3 is greater."},
            {"input": {"root": [5, 1, 4, None, None, 3, 6]},
             "explanation": "4 and 3 are in 5's right subtree but are smaller than 5."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                stack = [(build(root), None, None)]
                while stack:
                    node, low, high = stack.pop()
                    if node is None:
                        continue
                    if (low is not None and node[0] <= low) or (high is not None and node[0] >= high):
                        return False
                    stack.append((node[1], low, node[0]))
                    stack.append((node[2], node[0], high))
                return True
        """),
        "brute": joined(BUILD_TREE, """
            def solve(root):
                def values(node):
                    if node is None:
                        return []
                    return values(node[1]) + [node[0]] + values(node[2])
                def check(node):
                    if node is None:
                        return True
                    if any(v >= node[0] for v in values(node[1])) or any(v <= node[0] for v in values(node[2])):
                        return False
                    return check(node[1]) and check(node[2])
                return check(build(root))
        """),
        "random_input": """
            def random_input(rng):
                def grow(depth, low, high):
                    if depth == 0 or rng.random() < 0.3 or low > high:
                        return None
                    value = rng.randint(low, high)
                    if rng.random() < 0.15:
                        value = rng.randint(0, 20)
                    return [value, grow(depth - 1, low, value - 1), grow(depth - 1, value + 1, high)]
                tree = None
                while tree is None:
                    tree = grow(rng.randint(1, 5), 0, 20)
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
            "cb-valid-binary-search-tree", "Check a Binary Search Tree",
            "Can the candidate see that each node must respect bounds inherited from all its ancestors, not just "
            "its parent, and check them in one traversal.",
            ["**Passes a (low, high) range down the tree**, tightening it at each step.",
             "**Or checks that an in-order traversal is strictly increasing.**",
             "**Shows the parent-only check failing** on an example like [5, 1, 4, null, null, 3, 6].",
             "**Handles extreme values** (bounds as null or wider types) and duplicates (invalid)."],
            "compares each node only with its children; allows equal values; uses sentinel bounds that break at "
            "the integer limits.",
            "range passing or in-order check, correct, with O(n) complexity.",
            "either method with the counterexample to the parent-only check and the extreme-value handling.",
            "For each node, compare it with every value in both subtrees: O(n^2).",
            "DFS with an open (low, high) range, or in-order traversal checking strict increase. O(n) time, O(h) "
            "space.",
            "Duplicates (invalid); values at the 32-bit limits; a violation deep in a subtree; a single node.",
            "a correct check, possibly after seeing the parent-only check fail.",
            "range passing or in-order unaided.",
            "both methods with their trade-offs, and iterative versions for deep trees.",
        ),
    },
    {
        "slug": "cb-extra-characters-in-a-string",
        "title": "Fewest Leftover Characters",
        "text": "Given a string s and a list of dictionary words, cover parts of s with non-overlapping substrings "
                "that are dictionary words. Characters not covered are left over. Return the smallest possible "
                "number of leftover characters.",
        "signature": "fewestLeftover(s: string, words: list of strings) -> integer",
        "constraints": ["1 <= s.length <= 50", "1 <= words.length <= 50", "1 <= words[i].length <= 50",
                        "s and every word contain only lowercase English letters, and the words are all different"],
        "examples": [
            {"input": {"s": "sayhelloworld", "words": ["hello", "world"]},
             "explanation": "hello and world are covered, leaving the 3 letters of say."},
            {"input": {"s": "catsxdog", "words": ["cat", "cats", "dog"]},
             "explanation": "cats and dog are covered, leaving only the x."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s, words):
                # trie of the words, then dp[i] = fewest leftovers in s[i:]
                trie = {}
                for word in words:
                    node = trie
                    for letter in word:
                        node = node.setdefault(letter, {})
                    node['$'] = True
                n = len(s)
                dp = [0] * (n + 1)
                for i in range(n - 1, -1, -1):
                    dp[i] = dp[i + 1] + 1
                    node = trie
                    for j in range(i, n):
                        node = node.get(s[j])
                        if node is None:
                            break
                        if '$' in node:
                            dp[i] = min(dp[i], dp[j + 1])
                return dp[0]
        """,
        "brute": """
            def solve(s, words):
                def best(rest):
                    if rest == '':
                        return 0
                    options = [1 + best(rest[1:])]
                    for word in words:
                        if rest.startswith(word):
                            options.append(best(rest[len(word):]))
                    return min(options)
                return best(s)
        """,
        "random_input": """
            def random_input(rng):
                words = list({''.join(rng.choice('ab') for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 3))})
                return {'s': ''.join(rng.choice('abc') for _ in range(rng.randint(1, 9))), 'words': words}
        """,
        "brief": make_brief(
            "cb-extra-characters-in-a-string", "Fewest Leftover Characters",
            "Can the candidate set up a DP over positions (skip one character, or match a word here) and speed up "
            "the word matching with a set or a trie.",
            ["**Defines dp[i] as the fewest leftovers in s[i:]**, with the choice of skipping s[i] or covering a "
             "word starting at i.",
             "**Matches words efficiently**: a set of words with substring checks, or a trie walked from i that "
             "stops at the first dead end.",
             "**States complexity**: O(n^2) substring checks (O(n^3) counting substring cost) with a set, O(n^2) "
             "with a trie.",
             "**Explains why greedy longest match fails.**"],
            "greedy covering of the first or longest word; recursion without memoization.",
            "a correct memoized or bottom-up DP with set lookups.",
            "the DP with the trie optimization and a clear complexity comparison.",
            "Recursively either skip a character or take any word that starts here: exponential without "
            "memoization.",
            "Bottom-up DP from the end, walking a trie from each position. O(n^2 + total word length).",
            "No word matches (all leftover); s exactly one word (0); overlapping candidate words where the "
            "choice matters.",
            "a memoized DP with hints.",
            "the DP unaided with set lookups.",
            "all of Mid plus the trie and its trade-offs.",
        ),
    },
    {
        "slug": "cb-three-integer-sum",
        "title": "Triplets Summing to Zero",
        "text": "Given a list of integers nums, return every distinct triplet of values taken from three different "
                "positions that adds up to 0. Triplets with the same values count as the same, so list each only "
                "once. Return the triplets in any order, with the values inside each in any order.",
        "signature": "zeroTriplets(nums: list of integers) -> list of lists of three integers",
        "constraints": ["3 <= nums.length <= 3000", "-10^5 <= nums[i] <= 10^5"],
        "examples": [
            {"input": {"nums": [-1, 0, 1, 2, -1, -4]},
             "explanation": "-1 + -1 + 2 and -1 + 0 + 1 are the only distinct triplets that make 0."},
            {"input": {"nums": [0, 1, 1]}, "explanation": "The only triplet adds up to 2."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(nums):
                ordered = sorted(nums)
                found = []
                for i in range(len(ordered) - 2):
                    if i > 0 and ordered[i] == ordered[i - 1]:
                        continue
                    left, right = i + 1, len(ordered) - 1
                    while left < right:
                        total = ordered[i] + ordered[left] + ordered[right]
                        if total < 0:
                            left += 1
                        elif total > 0:
                            right -= 1
                        else:
                            found.append([ordered[i], ordered[left], ordered[right]])
                            left += 1
                            while left < right and ordered[left] == ordered[left - 1]:
                                left += 1
                            right -= 1
                return found
        """,
        "brute": """
            from itertools import combinations

            def solve(nums):
                return [list(t) for t in {tuple(sorted(c)) for c in combinations(nums, 3) if sum(c) == 0}]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-4, 4) for _ in range(rng.randint(3, 9))]}
        """,
        "brief": make_brief(
            "cb-three-integer-sum", "Triplets Summing to Zero",
            "Can the candidate reduce a 3-sum to repeated 2-sums on a sorted list with two pointers, and skip "
            "duplicates without a set of results.",
            ["**Sorts, fixes one value, and runs two pointers** on the rest.",
             "**Skips duplicate fixed values and duplicate pointer values** so each triplet appears once.",
             "**States O(n^2) time** and O(1) extra space beyond the sort and output.",
             "**Can contrast with a hash-set approach** and its de-duplication cost."],
            "O(n^3) with a set of sorted tuples and no improvement; duplicate triplets in the output.",
            "sort plus two pointers, with de-duplication possibly via a set; complexity stated.",
            "sort plus two pointers with in-place duplicate skipping and the reasoning for O(n^2).",
            "Check every triple and de-duplicate with a set of sorted tuples: O(n^3).",
            "Sort; for each distinct first value, two pointers find pairs summing to its negative. O(n^2) time.",
            "All zeros (one triplet); no triplet; many duplicates; only negative or only positive values.",
            "sort plus two pointers with hints on duplicates.",
            "the two-pointer solution unaided with duplicates skipped.",
            "all of Mid, and the generalization to k-sum.",
        ),
    },
    {
        "slug": "cb-max-water-container",
        "title": "Most Water Between Two Lines",
        "text": "heights[i] is the height of a vertical line standing at position i. Pick two lines; together with "
                "the ground they form a container that holds water up to the shorter line's height, over the "
                "distance between them. Return the largest amount of water a container can hold, which is "
                "(j - i) * min(heights[i], heights[j]) for lines i < j. In the pictures, | is a line and ~~ is one "
                "unit of water in the best container.",
        "signature": "maxWater(heights: list of integers) -> integer",
        "constraints": ["2 <= heights.length <= 10^5", "0 <= heights[i] <= 10^4"],
        "examples": [
            {"input": {"heights": [1, 8, 6, 2, 5, 4, 8, 3, 7]},
             "explanation": "The lines at positions 1 and 8 are 7 apart and the shorter is 7 tall: 7 * 7 = 49."},
            {"input": {"heights": [4, 3, 2, 1, 4]},
             "explanation": "The two lines of height 4 at the ends are 4 apart: 4 * 4 = 16."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(heights):
                n = len(heights)
                best = (-1, 0, 0)
                for i in range(n):
                    for j in range(i + 1, n):
                        best = max(best, ((j - i) * min(heights[i], heights[j]), i, j))
                _, left, right = best
                level = min(heights[left], heights[right])
                rows = []
                for row in range(max(heights), 0, -1):
                    line = ''
                    for k in range(n):
                        line += '|' if heights[k] >= row else ' '
                        if k < n - 1:
                            line += '~~' if left <= k < right and row <= level else '  '
                    rows.append(line.rstrip())
                return '\\n'.join(rows)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(heights):
                left, right = 0, len(heights) - 1
                best = 0
                while left < right:
                    best = max(best, (right - left) * min(heights[left], heights[right]))
                    if heights[left] < heights[right]:
                        left += 1
                    else:
                        right -= 1
                return best
        """,
        "brute": """
            def solve(heights):
                return max((j - i) * min(heights[i], heights[j])
                           for i in range(len(heights)) for j in range(i + 1, len(heights)))
        """,
        "random_input": """
            def random_input(rng):
                return {'heights': [rng.randint(0, 9) for _ in range(rng.randint(2, 9))]}
        """,
        "brief": make_brief(
            "cb-max-water-container", "Most Water Between Two Lines",
            "Can the candidate justify a two-pointer greedy: starting from the widest pair, moving the shorter "
            "line is the only move that can possibly improve the area.",
            ["**Starts with the widest container** (both ends).",
             "**Moves the pointer at the shorter line**, and explains why moving the taller one can never help "
             "(the width shrinks and the height is still capped by the shorter line).",
             "**States O(n) time and O(1) space.**",
             "**Distinguishes this from trapping rain water** (only two lines matter; lines between are "
             "ignored)."],
            "checks only adjacent lines or the two tallest; moves the taller pointer; confuses it with trapped "
            "rainwater.",
            "the two-pointer solution with a partial justification and complexity.",
            "the two-pointer solution with a crisp proof of why discarding the shorter line is safe.",
            "Check every pair: O(n^2).",
            "Two pointers from the ends, always moving the shorter line inward. O(n) time, O(1) space.",
            "Two lines; equal heights at both ends; zero-height lines; heights increasing toward the middle.",
            "two pointers after the brute force, with a hint.",
            "two pointers unaided with a justification.",
            "all of Mid with a rigorous argument.",
        ),
    },
]
