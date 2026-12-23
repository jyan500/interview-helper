"""Batch 21: the last Medium problems with several correct answers, and the first Medium class-design problems
(operations format, see batch10.py). See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

OPERATIONS_FORMAT = ("The examples list the calls in order as operations, with each call's arguments in arguments; the "
                     "first operation creates the object, and the result lists every call's return value, null when it "
                     "returns nothing")

PROBLEMS = [
    {
        "slug": "cb-pacific-atlantic-water-flow",
        "title": "Cells Draining to Both Oceans",
        "text": "heights is a grid of land heights. The Pacific Ocean touches the top and left edges, and the Atlantic "
                "touches the bottom and right edges. Rain on a cell can flow to a neighbor up, down, left or right if "
                "that neighbor is no higher, and from an edge cell straight into the ocean it touches. Return the "
                "coordinates [row, column] of every cell whose rain can reach both oceans, in any order.",
        "signature": "pacificAtlantic(heights: list of lists of integers) -> list of pairs of integers [row, column]",
        "constraints": ["1 <= rows, columns <= 200", "0 <= heights[r][c] <= 10^5"],
        "examples": [
            {"input": {"heights": [[1, 2, 3], [8, 9, 4], [7, 6, 5]]},
             "explanation": "Every cell except the 1 and 2 in the top row can drain both ways; those two reach only "
                            "the Pacific."},
            {"input": {"heights": [[1]]}, "explanation": "A single cell touches both oceans."},
        ],
        "compare": "unordered",
        "diagram": """
            def diagram(heights):
                return draw_grid(heights)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(heights):
                rows, columns = len(heights), len(heights[0])
                def reach(starts):
                    seen, stack = set(starts), list(starts)
                    while stack:
                        r, c = stack.pop()
                        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                            if 0 <= nr < rows and 0 <= nc < columns and (nr, nc) not in seen \\
                                    and heights[nr][nc] >= heights[r][c]:
                                seen.add((nr, nc))
                                stack.append((nr, nc))
                    return seen
                pacific = reach([(0, c) for c in range(columns)] + [(r, 0) for r in range(rows)])
                atlantic = reach([(rows - 1, c) for c in range(columns)] + [(r, columns - 1) for r in range(rows)])
                return [[r, c] for r, c in sorted(pacific & atlantic)]
        """,
        "brute": """
            def solve(heights):
                rows, columns = len(heights), len(heights[0])
                result = []
                for r in range(rows):
                    for c in range(columns):
                        seen, stack = {(r, c)}, [(r, c)]
                        pacific = atlantic = False
                        while stack:
                            cr, cc = stack.pop()
                            if cr == 0 or cc == 0:
                                pacific = True
                            if cr == rows - 1 or cc == columns - 1:
                                atlantic = True
                            for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                                if 0 <= nr < rows and 0 <= nc < columns and (nr, nc) not in seen \\
                                        and heights[nr][nc] <= heights[cr][cc]:
                                    seen.add((nr, nc))
                                    stack.append((nr, nc))
                        if pacific and atlantic:
                            result.append([r, c])
                return result
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'heights': [[rng.randint(0, 5) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-pacific-atlantic-water-flow", "Cells Draining to Both Oceans",
            "Can the candidate reverse the flow: search uphill from each ocean's edge, and intersect the two "
            "reachable sets.",
            ["**Searches from the ocean edges inward**, moving to neighbors that are equal or higher.",
             "**Intersects the Pacific-reachable and Atlantic-reachable sets.**",
             "**Explains why reversing beats a search from every cell** (O(rows x columns) versus O((rows x "
             "columns)^2)).",
             "**Handles equal heights** (water flows between them)."],
            "searches downhill from every cell without improvement; uses strict comparisons.",
            "a correct per-cell search, or the reverse search.",
            "the reverse search from both edges with the complexity argument.",
            "From every cell, search downhill to see which oceans it reaches: O((rows x columns)^2).",
            "Two uphill searches from the ocean edges, then intersect. O(rows x columns).",
            "One row or column (every cell qualifies); a flat grid; a single peak.",
            "a correct per-cell search.",
            "the reverse search with a hint.",
            "the reverse search unaided.",
        ),
    },
    {
        "slug": "cb-course-schedule-ii",
        "title": "Order to Take Every Course",
        "text": "There are n courses labeled 0 to n - 1. Each pair [a, b] in prerequisites means course b must be taken "
                "before course a. Return an order in which all courses can be taken, or an empty list if that's "
                "impossible. Any order that respects every prerequisite is accepted.",
        "signature": "findOrder(n: integer, prerequisites: list of pairs of integers [a, b]) -> list of integers",
        "constraints": ["1 <= n <= 2000", "0 <= prerequisites.length <= n(n - 1)", "0 <= a, b < n and a != b",
                        "No pair appears twice"],
        "examples": [
            {"input": {"n": 3, "prerequisites": [[2, 0], [2, 1]]},
             "explanation": "0 and 1 can come in either order before 2; any order that respects the prerequisites is "
                            "accepted."},
            {"input": {"n": 2, "prerequisites": [[0, 1], [1, 0]]},
             "explanation": "Each course needs the other first, so no order works."},
        ],
        "compare": "validate",
        "validate": """
            def validate(answer, n, prerequisites):
                needs = {i: [] for i in range(n)}
                for a, b in prerequisites:
                    needs[a].append(b)
                # is there any valid order at all?
                done, progress = set(), True
                while progress:
                    progress = False
                    for course in range(n):
                        if course not in done and all(b in done for b in needs[course]):
                            done.add(course)
                            progress = True
                possible = len(done) == n
                if answer == []:
                    return '' if not possible else 'an order exists but an empty list was returned'
                if sorted(answer) != list(range(n)):
                    return 'not every course exactly once'
                position = {course: i for i, course in enumerate(answer)}
                for a, b in prerequisites:
                    if position[b] > position[a]:
                        return 'course %d comes before its prerequisite %d' % (a, b)
                return ''
        """,
        "solve": """
            from collections import deque

            def solve(n, prerequisites):
                indegree = [0] * n
                after = [[] for _ in range(n)]
                for a, b in prerequisites:
                    after[b].append(a)
                    indegree[a] += 1
                queue = deque(i for i in range(n) if indegree[i] == 0)
                order = []
                while queue:
                    course = queue.popleft()
                    order.append(course)
                    for nxt in after[course]:
                        indegree[nxt] -= 1
                        if indegree[nxt] == 0:
                            queue.append(nxt)
                return order if len(order) == n else []
        """,
        "brute": """
            def solve(n, prerequisites):
                order, taken = [], set()
                while len(order) < n:
                    ready = [c for c in range(n) if c not in taken and all(b in taken for a, b in prerequisites if a == c)]
                    if not ready:
                        return []
                    choice = max(ready)
                    order.append(choice)
                    taken.add(choice)
                return order
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 6)
                pairs = [[a, b] for a in range(n) for b in range(n) if a != b]
                return {'n': n, 'prerequisites': rng.sample(pairs, rng.randint(0, min(len(pairs), 6)))}
        """,
        "brief": make_brief(
            "cb-course-schedule-ii", "Order to Take Every Course",
            "Can the candidate produce a topological order (Kahn's algorithm or DFS post-order) and detect cycles.",
            ["**Kahn's algorithm**: start from in-degree-0 courses, remove their edges, repeat.",
             "**Or DFS post-order reversed**, with three-state cycle detection.",
             "**Returns [] when not every course was ordered** (a cycle).",
             "**States O(n + prerequisites).**"],
            "orders by course label; misses cycles; wrong edge direction.",
            "a correct Kahn's or DFS ordering.",
            "either method with cycle detection explained and the edge direction right.",
            "Repeatedly pick any course whose prerequisites are taken: O(n x (n + E)).",
            "Kahn's algorithm. O(n + E).",
            "No prerequisites (any order); a cycle; disconnected groups.",
            "a correct order with help.",
            "Kahn's or DFS unaided.",
            "all of Mid plus why any topological order is acceptable.",
        ),
    },
    {
        "slug": "cb-accounts-merge",
        "title": "Merge Accounts by Shared Email",
        "text": "Each account is a list whose first item is a name and whose other items are email addresses. Two "
                "accounts belong to the same person if they share an email address (directly, or through other "
                "accounts); accounts with the same name but no shared email may be different people. Merge each "
                "person's accounts into one: the name followed by all their emails, sorted (by character codes) and "
                "without repeats. Return the merged accounts in any order.",
        "signature": "accountsMerge(accounts: list of lists of strings) -> list of lists of strings",
        "constraints": ["1 <= accounts.length <= 1000", "2 <= accounts[i].length <= 10",
                        "Names and emails are short strings; one person's accounts all have the same name"],
        "examples": [
            {"input": {"accounts": [["Ana", "a@x", "b@x"], ["Ben", "c@x"], ["Ana", "b@x", "d@x"], ["Ana", "e@x"]]},
             "explanation": "The first and third accounts share b@x and merge; the last Ana shares nothing, so she is "
                            "a different person."},
            {"input": {"accounts": [["Zoe", "z@q"]]}, "explanation": "A single account is returned as it is."},
        ],
        "compare": "unordered",
        "check_input": """
            def check_input(accounts):
                owner = {}
                for account in accounts:
                    for email in account[1:]:
                        if owner.setdefault(email, account[0]) != account[0]:
                            return 'an email is shared by two different names'
                return ''
        """,
        "solve": """
            def solve(accounts):
                parent = {}
                def find(x):
                    while parent[x] != x:
                        parent[x] = parent[parent[x]]
                        x = parent[x]
                    return x
                name_of = {}
                for account in accounts:
                    name, emails = account[0], account[1:]
                    for email in emails:
                        parent.setdefault(email, email)
                        name_of[email] = name
                    for email in emails[1:]:
                        parent[find(email)] = find(emails[0])
                groups = {}
                for email in parent:
                    groups.setdefault(find(email), []).append(email)
                return [[name_of[root]] + sorted(emails) for root, emails in groups.items()]
        """,
        "brute": """
            def solve(accounts):
                merged = [[a[0], set(a[1:])] for a in accounts]
                changed = True
                while changed:
                    changed = False
                    for i in range(len(merged)):
                        for j in range(i + 1, len(merged)):
                            if merged[i][1] & merged[j][1]:
                                merged[i][1] |= merged[j][1]
                                del merged[j]
                                changed = True
                                break
                        if changed:
                            break
                return [[name] + sorted(emails) for name, emails in merged]
        """,
        "random_input": """
            def random_input(rng):
                people = ['Ann', 'Bo', 'Ann']
                accounts = []
                for _ in range(rng.randint(1, 5)):
                    person = rng.randrange(3)
                    emails = rng.sample([f'{person}{k}@m' for k in range(4)], rng.randint(1, 3))
                    accounts.append([people[person]] + emails)
                return {'accounts': accounts}
        """,
        "brief": make_brief(
            "cb-accounts-merge", "Merge Accounts by Shared Email",
            "Can the candidate see connected components over emails and merge them with union-find or a graph "
            "traversal.",
            ["**Treats emails as nodes**, linking all emails within an account.",
             "**Union-find or DFS** to group connected emails.",
             "**Keeps the owner's name** per group and sorts each group's emails.",
             "**Explains why same-name accounts aren't merged** without a shared email."],
            "merges by name; merges only directly overlapping pairs once (misses chains).",
            "a correct union-find or graph solution.",
            "union-find with path compression, chains handled, and the name rule explained.",
            "Repeatedly merge any two accounts that share an email: O(n^2) or worse.",
            "Union-find over emails, then group and sort. Near O(E log E) with sorting.",
            "Same name, different people; chains of overlap; duplicate emails within an account.",
            "a correct merge with help.",
            "union-find or DFS unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-minimum-height-trees",
        "title": "Roots of Minimum Height",
        "text": "A tree has n nodes labeled 0 to n - 1 and the given undirected edges. Choosing a node as the root gives "
                "the tree a height: the number of edges on the longest path from the root down to a leaf. Return every "
                "node whose choice as root gives the smallest height, in any order.",
        "signature": "findMinHeightTrees(n: integer, edges: list of pairs of integers [a, b]) -> list of integers",
        "constraints": ["1 <= n <= 2 * 10^4", "edges.length == n - 1", "The edges form a tree"],
        "examples": [
            {"input": {"n": 6, "edges": [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5]]},
             "explanation": "The tree is a path, and its two middle nodes, 2 and 3, each give height 3."},
            {"input": {"n": 1, "edges": []}, "explanation": "A single node is the only root."},
        ],
        "compare": "unordered",
        "check_input": """
            def check_input(n, edges):
                if len(edges) != n - 1:
                    return 'not n - 1 edges'
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        x = parent[x]
                    return x
                for a, b in edges:
                    if find(a) == find(b):
                        return 'edges have a cycle'
                    parent[find(a)] = find(b)
                return ''
        """,
        "solve": """
            def solve(n, edges):
                if n <= 2:
                    return list(range(n))
                neighbors = [set() for _ in range(n)]
                for a, b in edges:
                    neighbors[a].add(b)
                    neighbors[b].add(a)
                leaves = [i for i in range(n) if len(neighbors[i]) == 1]
                remaining = n
                while remaining > 2:
                    remaining -= len(leaves)
                    next_leaves = []
                    for leaf in leaves:
                        other = neighbors[leaf].pop()
                        neighbors[other].discard(leaf)
                        if len(neighbors[other]) == 1:
                            next_leaves.append(other)
                    leaves = next_leaves
                return leaves
        """,
        "brute": """
            def solve(n, edges):
                neighbors = {i: [] for i in range(n)}
                for a, b in edges:
                    neighbors[a].append(b)
                    neighbors[b].append(a)
                def height(root):
                    depth, frontier, seen = 0, [root], {root}
                    while True:
                        nxt = [m for node in frontier for m in neighbors[node] if m not in seen]
                        if not nxt:
                            return depth
                        seen.update(nxt)
                        frontier = nxt
                        depth += 1
                heights = [height(i) for i in range(n)]
                return [i for i in range(n) if heights[i] == min(heights)]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 8)
                labels = list(range(n))
                rng.shuffle(labels)
                edges = [[labels[rng.randrange(i)], labels[i]] for i in range(1, n)]
                return {'n': n, 'edges': edges}
        """,
        "brief": make_brief(
            "cb-minimum-height-trees", "Roots of Minimum Height",
            "Can the candidate find a tree's center by peeling leaves layer by layer (topological trimming).",
            ["**Removes all current leaves repeatedly** until one or two nodes remain.",
             "**Explains why** the remaining nodes are the centers of the longest path.",
             "**Knows there are at most two answers.**",
             "**States O(n) time**, versus O(n^2) for a BFS from every node."],
            "BFS from every node without improvement; returns one node when there are two centers.",
            "the per-node BFS, correct, or trimming with bugs fixed.",
            "leaf trimming with the center argument.",
            "BFS height from every node: O(n^2).",
            "Trim leaves layer by layer. O(n).",
            "n = 1 or 2; a star; a path with even or odd length.",
            "a correct per-node BFS.",
            "leaf trimming with a hint.",
            "leaf trimming unaided with the reasoning.",
        ),
    },
    {
        "slug": "cb-set-zeroes-in-matrix",
        "title": "Zero Out Rows and Columns",
        "text": "Given a matrix, wherever a value is 0, set its entire row and column to 0. Do it in place using O(1) "
                "extra memory, and return the matrix. Only zeros present at the start count: zeros you write don't "
                "spread further.",
        "signature": "setZeroes(matrix: list of lists of integers) -> list of lists of integers",
        "constraints": ["1 <= rows, columns <= 200", "-2^31 <= matrix[r][c] <= 2^31 - 1"],
        "examples": [
            {"input": {"matrix": [[1, 2, 3], [4, 0, 6], [7, 8, 9]]},
             "explanation": "The 0 in the middle clears the middle row and the middle column."},
            {"input": {"matrix": [[0, 1], [1, 1]]}, "explanation": "The 0 clears the first row and the first column."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(matrix):
                return draw_grid(matrix)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(matrix):
                rows, columns = len(matrix), len(matrix[0])
                first_row_zero = any(matrix[0][c] == 0 for c in range(columns))
                first_column_zero = any(matrix[r][0] == 0 for r in range(rows))
                for r in range(1, rows):
                    for c in range(1, columns):
                        if matrix[r][c] == 0:
                            matrix[r][0] = matrix[0][c] = 0
                for r in range(1, rows):
                    for c in range(1, columns):
                        if matrix[r][0] == 0 or matrix[0][c] == 0:
                            matrix[r][c] = 0
                if first_row_zero:
                    for c in range(columns):
                        matrix[0][c] = 0
                if first_column_zero:
                    for r in range(rows):
                        matrix[r][0] = 0
                return matrix
        """,
        "brute": """
            def solve(matrix):
                rows = {r for r, row in enumerate(matrix) for value in row if value == 0}
                columns = {c for row in matrix for c, value in enumerate(row) if value == 0}
                return [[0 if r in rows or c in columns else value for c, value in enumerate(row)]
                        for r, row in enumerate(matrix)]
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'matrix': [[rng.choice((0, 1, 2, 3, 4)) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-set-zeroes-in-matrix", "Zero Out Rows and Columns",
            "Can the candidate meet O(1) space by using the first row and column as markers, handling them "
            "separately.",
            ["**Records which rows and columns have a zero** (sets first, O(rows + columns) space).",
             "**O(1) space**: stores the markers in the first row and column, with two flags for those themselves.",
             "**Avoids spreading written zeros** by marking first and clearing second.",
             "**States O(rows x columns) time.**"],
            "zeros while scanning, so new zeros spread; a full copy of the matrix.",
            "a correct marker-set solution.",
            "the first-row/column marker solution with the two flags explained.",
            "Record zero rows and columns in sets, then clear: O(rows + columns) space.",
            "First row and column as markers, plus two flags. O(1) extra space.",
            "A zero in the first row or column; no zeros; all zeros.",
            "a correct set-based solution.",
            "the O(1)-space version with hints.",
            "the O(1)-space version unaided.",
        ),
    },
    {
        "slug": "cb-string-encode-and-decode",
        "title": "Encode and Decode a List of Strings",
        "text": "Design two functions: encode(strs) turns a list of strings into a single string, and decode(s) turns "
                "that string back into the original list. The strings can contain any characters, including the ones "
                "you might want to use as separators. Return decode(encode(strs)), which must equal strs exactly.",
        "signature": "encode(strs: list of strings) -> string; decode(s: string) -> list of strings",
        "constraints": ["0 <= strs.length <= 200", "0 <= strs[i].length <= 200",
                        "strs[i] can contain any printable characters, including '#', ',' and digits"],
        "examples": [
            {"input": {"strs": ["neet", "code", "4#u"]},
             "explanation": "The round trip gives back the same three strings, even though one contains a digit and "
                            "a '#'."},
            {"input": {"strs": ["", ""]}, "explanation": "Two empty strings survive the round trip."},
        ],
        "compare": "exact",
        "solve": """
            def encode(strs):
                return ''.join(str(len(s)) + '#' + s for s in strs)

            def decode(s):
                result, i = [], 0
                while i < len(s):
                    j = s.index('#', i)
                    length = int(s[i:j])
                    result.append(s[j + 1:j + 1 + length])
                    i = j + 1 + length
                return result

            def solve(strs):
                return decode(encode(strs))
        """,
        "brute": """
            def solve(strs):
                return list(strs)
        """,
        "random_input": """
            def random_input(rng):
                return {'strs': [''.join(rng.choice('ab#1,') for _ in range(rng.randint(0, 4)))
                                 for _ in range(rng.randint(0, 5))]}
        """,
        "brief": make_brief(
            "cb-string-encode-and-decode", "Encode and Decode a List of Strings",
            "Can the candidate design a framing scheme that survives any characters, typically a length prefix.",
            ["**Explains why a plain separator fails** (it can appear inside a string).",
             "**Length-prefixes each string** (for example '4#neet'), reading the length up to the first '#' and "
             "then exactly that many characters.",
             "**Or escapes the separator** consistently.",
             "**Handles empty strings and an empty list.** O(total length)."],
            "joins with a separator that can appear in the data; can't tell an empty list from one empty string.",
            "a working length-prefix or escaping scheme.",
            "the length-prefix scheme with the edge cases traced.",
            "Escape every special character, then join with a separator.",
            "Length prefix plus a delimiter. O(total length).",
            "Empty list; empty strings; strings containing digits and '#'.",
            "a working scheme with help.",
            "the length-prefix scheme unaided.",
            "all of Mid plus a fixed-width binary length header.",
        ),
    },
    {
        "slug": "cb-range-sum-query-2d-immutable",
        "title": "Rectangle Sums in a Matrix",
        "text": "Design a class NumMatrix. NumMatrix(matrix) stores a matrix that never changes. sumRegion(row1, col1, "
                "row2, col2) returns the sum of the values in the rectangle from (row1, col1) to (row2, col2), "
                "including both corners. Each sumRegion call should take O(1) time.",
        "signature": "class NumMatrix { NumMatrix(matrix: list of lists of integers); sumRegion(row1, col1, row2, col2: "
                     "integers) -> integer }",
        "constraints": [OPERATIONS_FORMAT, "1 <= rows, columns <= 200", "-10^4 <= matrix[r][c] <= 10^4",
                        "0 <= row1 <= row2 < rows and 0 <= col1 <= col2 < columns", "At most 10^4 sumRegion calls"],
        "examples": [
            {"input": {"operations": ["NumMatrix", "sumRegion", "sumRegion"],
                       "arguments": [[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], [0, 0, 1, 1], [1, 1, 2, 2]]},
             "explanation": "The top-left 2 by 2 block adds to 1 + 2 + 4 + 5 = 12, and the bottom-right one to "
                            "5 + 6 + 8 + 9 = 28."},
            {"input": {"operations": ["NumMatrix", "sumRegion"], "arguments": [[[[-3]]], [0, 0, 0, 0]]},
             "explanation": "A single cell's rectangle is just that value."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                matrix = arguments[0][0]
                rows, columns = len(matrix), len(matrix[0])
                for r1, c1, r2, c2 in arguments[1:]:
                    if not (0 <= r1 <= r2 < rows and 0 <= c1 <= c2 < columns):
                        return 'rectangle out of range'
                return ''
        """,
        "solve": """
            class NumMatrix:
                def __init__(self, matrix):
                    rows, columns = len(matrix), len(matrix[0])
                    self.prefix = [[0] * (columns + 1) for _ in range(rows + 1)]
                    for r in range(rows):
                        for c in range(columns):
                            self.prefix[r + 1][c + 1] = (matrix[r][c] + self.prefix[r][c + 1] + self.prefix[r + 1][c]
                                                         - self.prefix[r][c])

                def sumRegion(self, row1, col1, row2, col2):
                    p = self.prefix
                    return p[row2 + 1][col2 + 1] - p[row1][col2 + 1] - p[row2 + 1][col1] + p[row1][col1]

            def solve(operations, arguments):
                grid = NumMatrix(*arguments[0])
                return [None] + [grid.sumRegion(*args) for args in arguments[1:]]
        """,
        "brute": """
            def solve(operations, arguments):
                matrix = arguments[0][0]
                return [None] + [sum(matrix[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))
                                 for r1, c1, r2, c2 in arguments[1:]]
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                matrix = [[rng.randint(-5, 5) for _ in range(columns)] for _ in range(rows)]
                operations, arguments = ['NumMatrix'], [[matrix]]
                for _ in range(rng.randint(1, 4)):
                    r1, r2 = sorted(rng.randrange(rows) for _ in range(2))
                    c1, c2 = sorted(rng.randrange(columns) for _ in range(2))
                    operations.append('sumRegion')
                    arguments.append([r1, c1, r2, c2])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-range-sum-query-2d-immutable", "Rectangle Sums in a Matrix",
            "Can the candidate build a 2-D prefix-sum table and answer each rectangle with inclusion-exclusion.",
            ["**Builds prefix[r][c] = sum of the rectangle from (0, 0)** with an extra zero row and column.",
             "**Answers with inclusion-exclusion**: total - top strip - left strip + overlap.",
             "**States O(rows x columns) to build, O(1) per query.**"],
            "sums each rectangle on demand; off-by-one errors in the inclusion-exclusion.",
            "a correct 2-D prefix-sum table.",
            "the table with the padding trick and the formula derived.",
            "Sum every cell of each rectangle: O(rows x columns) per query.",
            "2-D prefix sums with inclusion-exclusion. O(1) per query.",
            "Single-cell rectangles; the whole matrix; negative values.",
            "per-row prefix sums, or the 2-D table with help.",
            "the 2-D table unaided.",
            "all of Mid plus the mutable-matrix follow-up (2-D Fenwick tree).",
        ),
    },
    {
        "slug": "cb-minimum-stack",
        "title": "Stack That Knows Its Minimum",
        "text": "Design a class MinStack. MinStack() creates an empty stack. push(val) adds val on top. pop() removes "
                "the top value. top() returns the top value. getMin() returns the smallest value in the stack. Every "
                "operation must take O(1) time.",
        "signature": "class MinStack { MinStack(); push(val: integer); pop(); top() -> integer; getMin() -> integer }",
        "constraints": [OPERATIONS_FORMAT, "-2^31 <= val <= 2^31 - 1", "At most 3 * 10^4 calls",
                        "pop, top and getMin are only called when the stack is not empty"],
        "examples": [
            {"input": {"operations": ["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"],
                       "arguments": [[], [-2], [0], [-3], [], [], [], []]},
             "explanation": "The minimum is -3 until it is popped; then the top is 0 and the minimum is -2."},
            {"input": {"operations": ["MinStack", "push", "push", "getMin"], "arguments": [[], [5], [5], []]},
             "explanation": "Two equal values: the minimum is 5."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                size = 0
                for name in operations[1:]:
                    if name == 'push':
                        size += 1
                    elif size == 0:
                        return name + ' on an empty stack'
                    elif name == 'pop':
                        size -= 1
                return ''
        """,
        "solve": """
            class MinStack:
                def __init__(self):
                    self.items = []

                def push(self, val):
                    smallest = val if not self.items else min(val, self.items[-1][1])
                    self.items.append((val, smallest))

                def pop(self):
                    self.items.pop()

                def top(self):
                    return self.items[-1][0]

                def getMin(self):
                    return self.items[-1][1]

            def solve(operations, arguments):
                stack, results = MinStack(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'push':
                        results.append(stack.push(*args))
                    elif name == 'pop':
                        results.append(stack.pop())
                    elif name == 'top':
                        results.append(stack.top())
                    else:
                        results.append(stack.getMin())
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
                        items.pop()
                        results.append(None)
                    elif name == 'top':
                        results.append(items[-1])
                    else:
                        results.append(min(items))
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments, size = ['MinStack'], [[]], 0
                for _ in range(rng.randint(1, 10)):
                    name = rng.choice(['push'] + (['pop', 'top', 'getMin'] if size else []))
                    operations.append(name)
                    arguments.append([rng.randint(-5, 5)] if name == 'push' else [])
                    size += 1 if name == 'push' else -1 if name == 'pop' else 0
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-minimum-stack", "Stack That Knows Its Minimum",
            "Can the candidate keep the minimum available in O(1) through pops, by storing the minimum alongside "
            "each element or in a second stack.",
            ["**Stores each element with the minimum at that depth**, or keeps a separate stack of minimums.",
             "**Handles duplicates of the minimum** (a min stack must push on <=, or store pairs).",
             "**Explains why a single variable fails** after popping the minimum.",
             "**O(1) per operation.**"],
            "keeps one min variable that becomes wrong after a pop; scans for the minimum.",
            "a correct pair-stack or two-stack design.",
            "a design with the duplicate case handled and the single-variable pitfall explained.",
            "Scan the stack for the minimum on each getMin: O(n).",
            "Store (value, minimum so far) on each push. O(1) per operation.",
            "Popping the minimum; duplicates of the minimum; negative values.",
            "a working design with help.",
            "the pair stack unaided.",
            "all of Mid plus the O(1)-extra-space encoding trick.",
        ),
    },
    {
        "slug": "cb-online-stock-span",
        "title": "Stock Price Span",
        "text": "Design a class StockSpanner that receives a stock's daily prices one at a time. StockSpanner() starts "
                "with no prices. next(price) records today's price and returns its span: the number of consecutive "
                "days, counting back from today and including today, on which the price was at most today's price.",
        "signature": "class StockSpanner { StockSpanner(); next(price: integer) -> integer }",
        "constraints": [OPERATIONS_FORMAT, "1 <= price <= 10^5", "At most 10^4 calls to next"],
        "examples": [
            {"input": {"operations": ["StockSpanner", "next", "next", "next", "next", "next"],
                       "arguments": [[], [100], [80], [60], [70], [85]]},
             "explanation": "70 covers itself and the 60 before it (span 2); 85 covers 85, 70, 60 and 80 (span 4)."},
            {"input": {"operations": ["StockSpanner", "next", "next"], "arguments": [[], [5], [5]]},
             "explanation": "Equal prices count, so the second 5 has span 2."},
        ],
        "compare": "exact",
        "solve": """
            class StockSpanner:
                def __init__(self):
                    self.stack = []

                def next(self, price):
                    span = 1
                    while self.stack and self.stack[-1][0] <= price:
                        span += self.stack.pop()[1]
                    self.stack.append((price, span))
                    return span

            def solve(operations, arguments):
                spanner = StockSpanner()
                return [None] + [spanner.next(*args) for args in arguments[1:]]
        """,
        "brute": """
            def solve(operations, arguments):
                prices, results = [], [None]
                for args in arguments[1:]:
                    prices.append(args[0])
                    span = 0
                    for p in reversed(prices):
                        if p > args[0]:
                            break
                        span += 1
                    results.append(span)
                return results
        """,
        "random_input": """
            def random_input(rng):
                count = rng.randint(1, 8)
                return {'operations': ['StockSpanner'] + ['next'] * count,
                        'arguments': [[]] + [[rng.randint(1, 6)] for _ in range(count)]}
        """,
        "brief": make_brief(
            "cb-online-stock-span", "Stock Price Span",
            "Can the candidate apply a monotonic stack online, collapsing earlier days' spans so each price is "
            "popped once.",
            ["**Keeps a decreasing stack of (price, span).**",
             "**Pops every price at most today's**, adding their spans to today's.",
             "**Explains amortized O(1)** per call.",
             "**Handles equal prices** (they count)."],
            "scans back over all previous prices each day; uses strict comparison.",
            "a correct monotonic stack.",
            "the stack with the amortized argument and equal prices handled.",
            "Scan back over previous prices each day: O(n) per call.",
            "Monotonic stack of (price, span). Amortized O(1) per call.",
            "Increasing prices (spans grow); decreasing prices (all 1); equal prices.",
            "a correct but slower solution.",
            "the monotonic stack with a hint.",
            "the stack unaided with the amortized argument.",
        ),
    },
    {
        "slug": "cb-time-based-key-value-store",
        "title": "Time-Versioned Key-Value Store",
        "text": "Design a class TimeMap. TimeMap() creates an empty store. set(key, value, timestamp) stores value for "
                "key at that timestamp. get(key, timestamp) returns the value stored for key at the largest timestamp "
                "that is at most the given timestamp, or an empty string if there is none. Timestamps passed to set "
                "are strictly increasing across all calls.",
        "signature": "class TimeMap { TimeMap(); set(key: string, value: string, timestamp: integer); get(key: "
                     "string, timestamp: integer) -> string }",
        "constraints": [OPERATIONS_FORMAT, "1 <= key.length, value.length <= 100", "1 <= timestamp <= 10^7",
                        "set timestamps are strictly increasing", "At most 2 * 10^5 calls"],
        "examples": [
            {"input": {"operations": ["TimeMap", "set", "get", "get", "set", "get", "get"],
                       "arguments": [[], ["foo", "bar", 1], ["foo", 1], ["foo", 3], ["foo", "bar2", 4], ["foo", 4],
                                     ["foo", 5]]},
             "explanation": "At times 1 and 3 the latest value is bar; from time 4 on it is bar2."},
            {"input": {"operations": ["TimeMap", "set", "get"], "arguments": [[], ["k", "v", 10], ["k", 5]]},
             "explanation": "Nothing was stored for k at or before time 5, so the answer is empty."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(operations, arguments):
                last = 0
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'set':
                        if args[2] <= last:
                            return 'set timestamps are not strictly increasing'
                        last = args[2]
                return ''
        """,
        "solve": """
            from bisect import bisect_right

            class TimeMap:
                def __init__(self):
                    self.times, self.values = {}, {}

                def set(self, key, value, timestamp):
                    self.times.setdefault(key, []).append(timestamp)
                    self.values.setdefault(key, []).append(value)

                def get(self, key, timestamp):
                    i = bisect_right(self.times.get(key, []), timestamp)
                    return self.values[key][i - 1] if i else ''

            def solve(operations, arguments):
                store, results = TimeMap(), [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'set':
                        results.append(store.set(*args))
                    else:
                        results.append(store.get(*args))
                return results
        """,
        "brute": """
            def solve(operations, arguments):
                history, results = [], [None]
                for name, args in zip(operations[1:], arguments[1:]):
                    if name == 'set':
                        history.append(tuple(args))
                        results.append(None)
                    else:
                        key, time = args
                        matches = [(t, v) for k, v, t in history if k == key and t <= time]
                        results.append(max(matches)[1] if matches else '')
                return results
        """,
        "random_input": """
            def random_input(rng):
                operations, arguments, time = ['TimeMap'], [[]], 0
                for _ in range(rng.randint(1, 8)):
                    if rng.random() < 0.5:
                        time += rng.randint(1, 3)
                        operations.append('set')
                        arguments.append([rng.choice('ab'), rng.choice(['x', 'y', 'z']), time])
                    else:
                        operations.append('get')
                        arguments.append([rng.choice('ab'), rng.randint(1, time + 3)])
                return {'operations': operations, 'arguments': arguments}
        """,
        "brief": make_brief(
            "cb-time-based-key-value-store", "Time-Versioned Key-Value Store",
            "Can the candidate store per-key timestamps in sorted order (free, since sets arrive in increasing "
            "time) and binary search for the latest one at or before a query time.",
            ["**Appends (timestamp, value) per key**, relying on increasing timestamps to stay sorted.",
             "**Binary searches** for the last timestamp <= the query (upper bound minus one).",
             "**Returns an empty string** when the query is before the first timestamp or the key is unknown.",
             "**States O(1) set, O(log n) get.**"],
            "scans every timestamp on get; returns the latest value regardless of time.",
            "a correct per-key list with binary search.",
            "the design with the bisect boundary explained and edge cases.",
            "Scan all stored versions of the key on each get: O(n).",
            "Per-key sorted lists with binary search. O(1) set, O(log n) get.",
            "Query before the first set; an unknown key; query exactly at a timestamp.",
            "a correct but slower design.",
            "the binary-search design unaided.",
            "all of Mid plus what changes if timestamps arrive out of order.",
        ),
    },
]
