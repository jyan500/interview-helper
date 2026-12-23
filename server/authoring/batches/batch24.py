"""Batch 24: the last twelve Hard problems. See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-n-queens",
        "title": "All Peaceful Queen Boards",
        "text": "Return every way to place n queens on an n by n chessboard so that no two share a row, a column or a "
                "diagonal. Write each board as n strings, one per row from top to bottom, with 'Q' for a queen and '.' "
                "for an empty square. Return the boards in any order.",
        "signature": "solveNQueens(n: integer) -> list of boards, each a list of n strings",
        "constraints": ["1 <= n <= 9"],
        "examples": [
            {"input": {"n": 4}, "explanation": "There are two boards, mirror images of each other."},
            {"input": {"n": 1}, "explanation": "One queen on a 1 by 1 board."},
        ],
        "compare": "unordered",
        "solve": """
            def solve(n):
                boards, columns = [], []
                def place(row):
                    if row == n:
                        boards.append(['.' * c + 'Q' + '.' * (n - c - 1) for c in columns])
                        return
                    for c in range(n):
                        if all(c != pc and abs(c - pc) != row - pr for pr, pc in enumerate(columns)):
                            columns.append(c)
                            place(row + 1)
                            columns.pop()
                place(0)
                return boards
        """,
        "brute": """
            from itertools import permutations

            def solve(n):
                boards = []
                for columns in permutations(range(n)):
                    if len({r - c for r, c in enumerate(columns)}) == n and len({r + c for r, c in enumerate(columns)}) == n:
                        boards.append(['.' * c + 'Q' + '.' * (n - c - 1) for c in columns])
                return boards
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(1, 6)}
        """,
        "brief": make_brief(
            "cb-n-queens", "All Peaceful Queen Boards",
            "Can the candidate backtrack row by row with O(1) conflict checks and build the board strings.",
            ["**One queen per row**; tracks used columns and both diagonals (r - c, r + c).",
             "**Backtracks cleanly** and builds each board's strings when a placement completes.",
             "**Discusses complexity** (about O(n!)) and symmetry or bitmask optimizations."],
            "checks conflicts by scanning the whole board; misses a diagonal direction.",
            "correct backtracking with set-based checks.",
            "backtracking with O(1) checks and optimizations discussed.",
            "Try every column permutation and check diagonals: O(n! x n).",
            "Row-by-row backtracking with column and diagonal sets. Roughly O(n!).",
            "n = 1; n = 2 and 3 (no boards); n = 4.",
            "(rarely asked) backtracking with help.",
            "backtracking with diagonal sets after hints.",
            "backtracking unaided with optimizations.",
        ),
    },
    {
        "slug": "cb-word-break-ii",
        "title": "All Sentences From Dictionary Words",
        "text": "Given a string s and a list of dictionary words, return every sentence formed by splitting s into "
                "dictionary words (a word may be used more than once), with the words separated by single spaces. "
                "Return the sentences in any order.",
        "signature": "wordBreak(s: string, words: list of strings) -> list of strings",
        "constraints": ["1 <= s.length <= 20", "1 <= words.length <= 1000", "1 <= words[i].length <= 10",
                        "s and every word contain only lowercase English letters, and the words are all different"],
        "examples": [
            {"input": {"s": "penpineapple", "words": ["pen", "pine", "apple", "pineapple"]},
             "explanation": "After pen, the rest splits either as pine apple or as pineapple."},
            {"input": {"s": "abc", "words": ["ab", "x"]}, "explanation": "After ab, the c isn't a word."},
        ],
        "compare": "unordered",
        "solve": """
            from functools import lru_cache

            def solve(s, words):
                vocabulary = set(words)
                @lru_cache(maxsize=None)
                def sentences(start):
                    if start == len(s):
                        return [[]]
                    result = []
                    for end in range(start + 1, len(s) + 1):
                        if s[start:end] in vocabulary:
                            for rest in sentences(end):
                                result.append([s[start:end]] + rest)
                    return result
                return [' '.join(parts) for parts in sentences(0)]
        """,
        "brute": """
            def solve(s, words):
                n = len(s)
                found = []
                for mask in range(1 << (n - 1)):
                    pieces, start = [], 0
                    for i in range(1, n):
                        if mask >> (i - 1) & 1:
                            pieces.append(s[start:i])
                            start = i
                    pieces.append(s[start:])
                    if all(p in words for p in pieces):
                        found.append(' '.join(pieces))
                return found
        """,
        "random_input": """
            def random_input(rng):
                words = list({''.join(rng.choice('ab') for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 4))})
                if rng.random() < 0.7:
                    s = ''.join(rng.choice(words) for _ in range(rng.randint(1, 4)))
                else:
                    s = ''.join(rng.choice('ab') for _ in range(rng.randint(1, 8)))
                return {'s': s, 'words': words}
        """,
        "brief": make_brief(
            "cb-word-break-ii", "All Sentences From Dictionary Words",
            "Can the candidate enumerate all splits with memoized backtracking over suffixes, and reason about the "
            "exponential output.",
            ["**Memoizes the sentences for each suffix start.**",
             "**Uses a set for dictionary lookup.**",
             "**Discusses why output can be exponential** (and pruning with the yes/no word-break DP first).",
             "**Builds sentences with single spaces.**"],
            "returns only true/false; recomputes suffixes repeatedly; misses reused words.",
            "correct backtracking, possibly without memoization.",
            "memoized backtracking with the exponential-output discussion.",
            "Try every set of cut positions: O(2^n x n).",
            "Memoized recursion over suffix starts. Output-bound.",
            "No sentence; a word reused; overlapping dictionary words.",
            "(rarely asked) backtracking with help.",
            "memoized backtracking after a hint.",
            "memoized backtracking unaided with pruning.",
        ),
    },
    {
        "slug": "cb-reconstruct-flight-path",
        "title": "Reconstruct an Itinerary",
        "text": "tickets lists flights as [from, to] airport codes (three capital letters). Starting at \"JFK\", build an "
                "itinerary that uses every ticket exactly once. At least one such itinerary exists. If several do, "
                "return the one that comes first alphabetically when compared airport by airport. Return the list of "
                "airports visited in order.",
        "signature": "findItinerary(tickets: list of pairs of strings) -> list of strings",
        "constraints": ["1 <= tickets.length <= 300", "Every code is three capital letters",
                        "At least one itinerary from JFK uses every ticket"],
        "examples": [
            {"input": {"tickets": [["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]]},
             "explanation": "KUL comes first alphabetically, but flying there first would strand the other tickets."},
            {"input": {"tickets": [["JFK", "ATL"], ["ATL", "JFK"], ["JFK", "SFO"]]},
             "explanation": "JFK, ATL, JFK, SFO uses all three tickets."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(tickets):
                # some ordering of all tickets must form a path from JFK
                remaining = {}
                for a, b in tickets:
                    remaining.setdefault(a, []).append(b)
                def walk(node, left):
                    if left == 0:
                        return True
                    for i, nxt in enumerate(remaining.get(node, [])):
                        if nxt is not None:
                            remaining[node][i] = None
                            if walk(nxt, left - 1):
                                return True
                            remaining[node][i] = nxt
                    return False
                return '' if walk('JFK', len(tickets)) else 'no itinerary uses every ticket'
        """,
        "solve": """
            def solve(tickets):
                routes = {}
                for a, b in sorted(tickets, reverse=True):
                    routes.setdefault(a, []).append(b)
                path, stack = [], ['JFK']
                while stack:
                    while routes.get(stack[-1]):
                        stack.append(routes[stack[-1]].pop())
                    path.append(stack.pop())
                return path[::-1]
        """,
        "brute": """
            def solve(tickets):
                ordered = sorted(tickets)
                used = [False] * len(ordered)
                path = ['JFK']
                def search():
                    if len(path) == len(ordered) + 1:
                        return True
                    for i, (a, b) in enumerate(ordered):
                        if not used[i] and a == path[-1]:
                            used[i] = True
                            path.append(b)
                            if search():
                                return True
                            path.pop()
                            used[i] = False
                    return False
                search()
                return path
        """,
        "random_input": """
            def random_input(rng):
                airports = ['JFK', 'ATL', 'SFO', 'LAX']
                path = ['JFK']
                for _ in range(rng.randint(1, 6)):
                    path.append(rng.choice([a for a in airports if a != path[-1]]))
                tickets = [[a, b] for a, b in zip(path, path[1:])]
                rng.shuffle(tickets)
                return {'tickets': tickets}
        """,
        "brief": make_brief(
            "cb-reconstruct-flight-path", "Reconstruct an Itinerary",
            "Can the candidate find an Eulerian path (Hierholzer's algorithm) with lexical ordering, and see why "
            "greedy smallest-next fails without backtracking.",
            ["**Builds adjacency lists sorted lexically.**",
             "**Hierholzer's algorithm**: follow edges until stuck, then add the airport to the path; reverse at "
             "the end.",
             "**Or backtracking DFS** trying destinations in order, undoing dead ends.",
             "**States O(E log E)** for Hierholzer's with sorting."],
            "greedy smallest destination without backtracking (strands tickets); revisits tickets.",
            "correct backtracking DFS in lexical order.",
            "Hierholzer's algorithm with the dead-end reasoning explained.",
            "Backtracking over tickets in sorted order: exponential worst case.",
            "Hierholzer's algorithm with sorted adjacency. O(E log E).",
            "A dead-end destination that sorts first; repeated tickets; a single ticket.",
            "(rarely asked) backtracking with help.",
            "backtracking unaided.",
            "Hierholzer's algorithm unaided.",
        ),
    },
    {
        "slug": "cb-foreign-dictionary",
        "title": "Alien Alphabet Order",
        "text": "An alien language uses lowercase English letters in an unknown order. words is a list of words sorted in "
                "that language's dictionary order: words compare by their first differing letter, and a word comes "
                "before any longer word it is a prefix of. Return a string of every letter that appears in words, in an "
                "order consistent with the list, or an empty string if no order is consistent. Any consistent order is "
                "accepted.",
        "signature": "alienOrder(words: list of strings) -> string",
        "constraints": ["1 <= words.length <= 100", "1 <= words[i].length <= 100",
                        "words contain only lowercase English letters"],
        "examples": [
            {"input": {"words": ["zx", "zy", "xz"]},
             "explanation": "zx before zy puts x before y, and zy before xz puts z before x, so the order is z, x, y."},
            {"input": {"words": ["abc", "ab"]},
             "explanation": "ab is a prefix of abc, so it should have come first: no order fits."},
        ],
        "compare": "validate",
        "validate": """
            def validate(answer, words):
                if not isinstance(answer, str):
                    return 'not a string'
                letters = {c for w in words for c in w}
                rules, broken = set(), False
                for a, b in zip(words, words[1:]):
                    for x, y in zip(a, b):
                        if x != y:
                            rules.add((x, y))
                            break
                    else:
                        if len(a) > len(b):
                            broken = True
                # is any order possible?
                possible = not broken
                if possible:
                    order, remaining = [], set(letters)
                    while remaining:
                        free = [c for c in remaining if not any(y == c and x in remaining for x, y in rules)]
                        if not free:
                            possible = False
                            break
                        remaining.discard(free[0])
                if answer == '':
                    return '' if not possible else 'an order exists but an empty string was returned'
                if not possible:
                    return 'no order fits, but a non-empty string was returned'
                if sorted(answer) != sorted(letters):
                    return 'not every letter exactly once'
                position = {c: i for i, c in enumerate(answer)}
                for x, y in rules:
                    if position[x] > position[y]:
                        return '%s must come before %s' % (x, y)
                return ''
        """,
        "solve": """
            from collections import deque

            def solve(words):
                letters = {c for w in words for c in w}
                after = {c: set() for c in letters}
                indegree = {c: 0 for c in letters}
                for a, b in zip(words, words[1:]):
                    for x, y in zip(a, b):
                        if x != y:
                            if y not in after[x]:
                                after[x].add(y)
                                indegree[y] += 1
                            break
                    else:
                        if len(a) > len(b):
                            return ''
                queue = deque(sorted(c for c in letters if indegree[c] == 0))
                order = []
                while queue:
                    c = queue.popleft()
                    order.append(c)
                    for nxt in sorted(after[c]):
                        indegree[nxt] -= 1
                        if indegree[nxt] == 0:
                            queue.append(nxt)
                return ''.join(order) if len(order) == len(letters) else ''
        """,
        "brute": """
            from itertools import permutations

            def solve(words):
                letters = sorted({c for w in words for c in w})
                for order in permutations(letters):
                    rank = {c: i for i, c in enumerate(order)}
                    keys = [[rank[c] for c in w] for w in words]
                    if all(a <= b for a, b in zip(keys, keys[1:])):
                        return ''.join(order)
                return ''
        """,
        "random_input": """
            def random_input(rng):
                alphabet = list('abcd')
                rng.shuffle(alphabet)
                rank = {c: i for i, c in enumerate(alphabet)}
                words = [''.join(rng.choice('abcd') for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 5))]
                if rng.random() < 0.7:
                    words.sort(key=lambda w: [rank[c] for c in w])
                return {'words': words}
        """,
        "brief": make_brief(
            "cb-foreign-dictionary", "Alien Alphabet Order",
            "Can the candidate derive ordering rules from adjacent words and topologically sort the letters, "
            "detecting contradictions.",
            ["**Compares adjacent words** at the first differing letter to get one rule each.",
             "**Detects the prefix contradiction** (a longer word before its own prefix).",
             "**Topological sort** (Kahn's or DFS), returning empty on a cycle.",
             "**Includes letters with no rules.** O(total characters)."],
            "compares non-adjacent pairs or every differing letter; misses the prefix case; drops isolated letters.",
            "a correct graph build and topological sort.",
            "the solution with both contradiction cases explained.",
            "Try every letter permutation and check the list: factorial.",
            "Rules from adjacent words, then topological sort. O(total characters).",
            "A single word (any order of its letters); prefix contradiction; a cycle.",
            "(rarely asked) a graph build with help.",
            "the topological sort with hints.",
            "the full solution unaided.",
        ),
    },
    {
        "slug": "cb-critical-edges-in-minimum-spanning-tree",
        "title": "Critical Edges of a Minimum Spanning Tree",
        "text": "A connected weighted undirected graph has n nodes labeled 0 to n - 1, and edges[i] = [a, b, weight]. A "
                "minimum spanning tree connects every node with the smallest total weight. An edge is critical if "
                "removing it from the graph makes the minimum total weight larger (or disconnects the graph). An edge "
                "is pseudo-critical if it is in at least one minimum spanning tree but is not critical. Return "
                "[critical edge indices, pseudo-critical edge indices], each list sorted in increasing order.",
        "signature": "findCriticalAndPseudoCriticalEdges(n: integer, edges: list of triples [a, b, weight]) -> pair of "
                     "lists of integers",
        "constraints": ["2 <= n <= 100", "1 <= edges.length <= 200", "1 <= weight <= 1000",
                        "The graph is connected, with no repeated edges and no self-loops"],
        "examples": [
            {"input": {"n": 3, "edges": [[0, 1, 1], [1, 2, 2], [0, 2, 3]]},
             "explanation": "Every minimum tree uses the edges weighing 1 and 2, and never the one weighing 3."},
            {"input": {"n": 4, "edges": [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 1]]},
             "explanation": "Any three of the four equal edges form a minimum tree, so all are pseudo-critical."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(n, edges):
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        x = parent[x]
                    return x
                for a, b, w in edges:
                    parent[find(a)] = find(b)
                return '' if len({find(i) for i in range(n)}) == 1 else 'graph is not connected'
        """,
        "solve": """
            def solve(n, edges):
                order = sorted(range(len(edges)), key=lambda i: edges[i][2])
                def mst(skip=None, force=None):
                    parent = list(range(n))
                    def find(x):
                        while parent[x] != x:
                            parent[x] = parent[parent[x]]
                            x = parent[x]
                        return x
                    total, joined = 0, 0
                    if force is not None:
                        a, b, w = edges[force]
                        parent[find(a)] = find(b)
                        total, joined = w, 1
                    for i in order:
                        if i == skip:
                            continue
                        a, b, w = edges[i]
                        if find(a) != find(b):
                            parent[find(a)] = find(b)
                            total += w
                            joined += 1
                    return total if joined == n - 1 else float('inf')
                best = mst()
                critical, pseudo = [], []
                for i in range(len(edges)):
                    if mst(skip=i) > best:
                        critical.append(i)
                    elif mst(force=i) == best:
                        pseudo.append(i)
                return [critical, pseudo]
        """,
        "brute": """
            from itertools import combinations

            def solve(n, edges):
                def spans(chosen):
                    parent = list(range(n))
                    def find(x):
                        while parent[x] != x:
                            x = parent[x]
                        return x
                    for i in chosen:
                        a, b, _ = edges[i]
                        if find(a) == find(b):
                            return False
                        parent[find(a)] = find(b)
                    return True
                trees = [c for c in combinations(range(len(edges)), n - 1) if spans(c)]
                weight = lambda t: sum(edges[i][2] for i in t)
                best = min(weight(t) for t in trees)
                minimum = [set(t) for t in trees if weight(t) == best]
                critical = [i for i in range(len(edges)) if all(i in t for t in minimum)]
                pseudo = [i for i in range(len(edges)) if i not in critical and any(i in t for t in minimum)]
                return [critical, pseudo]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(2, 5)
                edges = {(rng.randrange(i), i): rng.randint(1, 3) for i in range(1, n)}
                for _ in range(rng.randint(0, 3)):
                    a, b = sorted(rng.sample(range(n), 2))
                    edges.setdefault((a, b), rng.randint(1, 3))
                return {'n': n, 'edges': [[a, b, w] for (a, b), w in edges.items()]}
        """,
        "brief": make_brief(
            "cb-critical-edges-in-minimum-spanning-tree",
            "Critical Edges of a Minimum Spanning Tree",
            "Can the candidate classify edges by rerunning Kruskal's with an edge excluded (critical test) or forced "
            "in (pseudo-critical test).",
            ["**Computes the base MST weight** with Kruskal's.",
             "**Critical**: excluding the edge raises the MST weight or disconnects the graph.",
             "**Pseudo-critical**: not critical, and forcing it in still gives the base weight.",
             "**States O(E^2 x alpha(n))** for 2E reruns."],
            "only reports the edges of one MST; confuses the two definitions.",
            "a correct exclude/force classification.",
            "the classification with both definitions explained and complexity stated.",
            "Enumerate every spanning tree: exponential.",
            "Kruskal's rerun per edge, excluded and forced. O(E^2 log E).",
            "All equal weights; a bridge edge (always critical); a heaviest edge on a cycle (neither).",
            "(rarely asked) the idea with help.",
            "the classification with hints.",
            "the classification unaided.",
        ),
    },
    {
        "slug": "cb-build-a-matrix-with-conditions",
        "title": "Build a Matrix From Ordering Rules",
        "text": "Build a k by k matrix that contains each number from 1 to k exactly once, with 0 in every other cell. Each "
                "[above, below] in rowConditions requires above to be in a strictly higher row than below, and each "
                "[left, right] in colConditions requires left to be in a strictly earlier column than right. Return any "
                "matrix that meets every condition, or an empty list if none exists.",
        "signature": "buildMatrix(k: integer, rowConditions: list of pairs, colConditions: list of pairs) -> k by k "
                     "matrix of integers",
        "constraints": ["2 <= k <= 400", "1 <= rowConditions.length, colConditions.length <= 10^4",
                        "Every number in a condition is from 1 to k, and the two numbers differ"],
        "examples": [
            {"input": {"k": 2, "rowConditions": [[1, 2]], "colConditions": [[2, 1]]},
             "explanation": "1 goes in the top row and 2 below it, with 2 in the left column and 1 to its right; any "
                            "matrix meeting the conditions is accepted."},
            {"input": {"k": 2, "rowConditions": [[1, 2], [2, 1]], "colConditions": [[1, 2]]},
             "explanation": "1 must be above 2 and 2 above 1, which is impossible."},
        ],
        "compare": "validate",
        "validate": """
            def validate(answer, k, rowConditions, colConditions):
                def orderable(pairs):
                    remaining = set(range(1, k + 1))
                    while remaining:
                        free = [v for v in remaining if not any(b == v and a in remaining for a, b in pairs)]
                        if not free:
                            return False
                        remaining.discard(free[0])
                    return True
                possible = orderable(rowConditions) and orderable(colConditions)
                if answer == []:
                    return '' if not possible else 'a matrix exists but an empty list was returned'
                if not possible:
                    return 'no matrix fits, but one was returned'
                if len(answer) != k or any(len(row) != k for row in answer):
                    return 'not k by k'
                where = {}
                for r, row in enumerate(answer):
                    for c, value in enumerate(row):
                        if value:
                            where.setdefault(value, []).append((r, c))
                if sorted(where) != list(range(1, k + 1)) or any(len(v) != 1 for v in where.values()):
                    return 'each number from 1 to k must appear exactly once'
                if any(not 0 <= v <= k for row in answer for v in row):
                    return 'cells must be 0 or a number from 1 to k'
                for a, b in rowConditions:
                    if where[a][0][0] >= where[b][0][0]:
                        return '%d is not above %d' % (a, b)
                for a, b in colConditions:
                    if where[a][0][1] >= where[b][0][1]:
                        return '%d is not left of %d' % (a, b)
                return ''
        """,
        "solve": """
            from collections import deque

            def solve(k, rowConditions, colConditions):
                def order(pairs):
                    after = {v: [] for v in range(1, k + 1)}
                    indegree = {v: 0 for v in range(1, k + 1)}
                    for a, b in pairs:
                        after[a].append(b)
                        indegree[b] += 1
                    queue = deque(v for v in range(1, k + 1) if indegree[v] == 0)
                    result = []
                    while queue:
                        v = queue.popleft()
                        result.append(v)
                        for nxt in after[v]:
                            indegree[nxt] -= 1
                            if indegree[nxt] == 0:
                                queue.append(nxt)
                    return result if len(result) == k else None
                rows, columns = order(rowConditions), order(colConditions)
                if rows is None or columns is None:
                    return []
                row_of = {v: i for i, v in enumerate(rows)}
                column_of = {v: i for i, v in enumerate(columns)}
                matrix = [[0] * k for _ in range(k)]
                for v in range(1, k + 1):
                    matrix[row_of[v]][column_of[v]] = v
                return matrix
        """,
        "brute": """
            from itertools import permutations

            def solve(k, rowConditions, colConditions):
                def first_order(pairs):
                    for perm in permutations(range(1, k + 1)):
                        position = {v: i for i, v in enumerate(perm)}
                        if all(position[a] < position[b] for a, b in pairs):
                            return position
                    return None
                rows, columns = first_order(rowConditions), first_order(colConditions)
                if rows is None or columns is None:
                    return []
                matrix = [[0] * k for _ in range(k)]
                for v in range(1, k + 1):
                    matrix[rows[v]][columns[v]] = v
                return matrix
        """,
        "random_input": """
            def random_input(rng):
                k = rng.randint(2, 4)
                def pairs():
                    return [rng.sample(range(1, k + 1), 2) for _ in range(rng.randint(1, 4))]
                return {'k': k, 'rowConditions': pairs(), 'colConditions': pairs()}
        """,
        "brief": make_brief(
            "cb-build-a-matrix-with-conditions", "Build a Matrix From Ordering Rules",
            "Can the candidate see two independent topological sorts (one for rows, one for columns) and combine "
            "them into a placement.",
            ["**Topologically sorts the row conditions** to give each number a row, and separately the column "
             "conditions for a column.",
             "**Returns an empty list if either has a cycle.**",
             "**Places number v at (row position, column position)**; the rest stay 0.",
             "**States O(k + conditions).**"],
            "tries to satisfy both kinds of conditions in one ordering; misses cycles.",
            "two correct topological sorts combined.",
            "the decomposition into independent row and column orders explained.",
            "Try every order of rows and columns: factorial.",
            "Two topological sorts, then place each number. O(k + conditions).",
            "A cycle in either set of conditions; duplicate conditions; k = 2.",
            "(rarely asked) the idea with help.",
            "the two sorts with a hint.",
            "the decomposition unaided.",
        ),
    },
    {
        "slug": "cb-greatest-common-divisor-traversal",
        "title": "Moving by Common Divisors",
        "text": "Given a list of positive integers nums, you may move between positions i and j when the greatest common "
                "divisor of nums[i] and nums[j] is greater than 1. Return true if, for every pair of positions, you can "
                "get from one to the other in some number of moves, and false otherwise.",
        "signature": "canTraverseAllPairs(nums: list of integers) -> boolean",
        "constraints": ["1 <= nums.length <= 10^5", "1 <= nums[i] <= 10^5"],
        "examples": [
            {"input": {"nums": [4, 9, 6]},
             "explanation": "4 and 6 share 2, and 9 and 6 share 3, so every position connects through 6."},
            {"input": {"nums": [5, 7]}, "explanation": "5 and 7 share no divisor above 1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                n = len(nums)
                if n == 1:
                    return True
                if 1 in nums:
                    return False
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        parent[x] = parent[parent[x]]
                        x = parent[x]
                    return x
                owner = {}
                for i, value in enumerate(nums):
                    factor = 2
                    while factor * factor <= value:
                        if value % factor == 0:
                            if factor in owner:
                                parent[find(i)] = find(owner[factor])
                            else:
                                owner[factor] = i
                            while value % factor == 0:
                                value //= factor
                        factor += 1
                    if value > 1:
                        if value in owner:
                            parent[find(i)] = find(owner[value])
                        else:
                            owner[value] = i
                return len({find(i) for i in range(n)}) == 1
        """,
        "brute": """
            from math import gcd

            def solve(nums):
                n = len(nums)
                seen, stack = {0}, [0]
                while stack:
                    i = stack.pop()
                    for j in range(n):
                        if j not in seen and gcd(nums[i], nums[j]) > 1:
                            seen.add(j)
                            stack.append(j)
                return len(seen) == n
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(1, 30) for _ in range(rng.randint(1, 6))]}
        """,
        "brief": make_brief(
            "cb-greatest-common-divisor-traversal", "Moving by Common Divisors",
            "Can the candidate avoid comparing all pairs by linking positions through their prime factors with "
            "union-find.",
            ["**Factorizes each value** (trial division or a sieve of smallest prime factors).",
             "**Unions each position with the first position seen for each of its primes.**",
             "**Checks for a single component**, handling 1s (which connect to nothing) and length 1.",
             "**States O(n sqrt V)** or O(n log V) with a sieve."],
            "checks gcd for every pair (O(n^2)); forgets that a 1 can't connect.",
            "a correct pairwise or factor-based union-find.",
            "the prime-factor union-find with a sieve and the edge cases.",
            "Graph search testing gcd between every pair: O(n^2 log V).",
            "Union-find through prime factors. O(n sqrt V), or O(n log V) with a sieve.",
            "A single number (true); a 1 among others (false); all equal primes.",
            "(rarely asked) the pairwise search.",
            "the factor-based union-find with hints.",
            "the factor-based union-find unaided.",
        ),
    },
    {
        "slug": "cb-count-subsequences",
        "title": "Count Subsequences Equal to a Word",
        "text": "Given strings s and t, return how many subsequences of s equal t. Subsequences are counted by which "
                "positions of s they use, so the same letters taken from different positions count separately.",
        "signature": "numDistinct(s: string, t: string) -> integer",
        "constraints": ["1 <= s.length, t.length <= 1000", "Both contain only English letters",
                        "The answer fits in a 32-bit integer"],
        "examples": [
            {"input": {"s": "aabb", "t": "ab"}, "explanation": "Either a can pair with either b: 2 * 2 = 4 ways."},
            {"input": {"s": "abc", "t": "d"}, "explanation": "s has no d."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s, t):
                ways = [1] + [0] * len(t)
                for letter in s:
                    for j in range(len(t), 0, -1):
                        if t[j - 1] == letter:
                            ways[j] += ways[j - 1]
                return ways[len(t)]
        """,
        "brute": """
            from itertools import combinations

            def solve(s, t):
                return sum(1 for positions in combinations(range(len(s)), len(t))
                           if all(s[p] == c for p, c in zip(positions, t)))
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('ab') for _ in range(rng.randint(1, 8))),
                        't': ''.join(rng.choice('ab') for _ in range(rng.randint(1, 3)))}
        """,
        "brief": make_brief(
            "cb-count-subsequences", "Count Subsequences Equal to a Word",
            "Can the candidate set up a counting DP over prefixes of both strings and reduce it to one row.",
            ["**dp[i][j] = ways the first i letters of s form the first j of t**: skip s[i], plus use it when it "
             "matches t[j].",
             "**dp[i][0] = 1** (the empty subsequence).",
             "**One row updated from right to left.** O(m x n) time, O(n) space."],
            "counts distinct strings instead of positions; exponential enumeration.",
            "a correct 2-D DP.",
            "the 1-row DP with the update direction explained.",
            "Enumerate every choice of positions: exponential.",
            "Counting DP in one row, right to left. O(m x n) time, O(n) space.",
            "t longer than s (0); t equal to s (1); repeated letters.",
            "(rarely asked) a memoized recursion with help.",
            "the 2-D DP with hints.",
            "the 1-row DP unaided.",
        ),
    },
    {
        "slug": "cb-burst-balloons",
        "title": "Burst Balloons for the Most Coins",
        "text": "Balloons stand in a row, balloon i painted with nums[i]. Bursting balloon i earns its value times the "
                "values of its current left and right neighbors (a missing neighbor counts as 1), and then those "
                "neighbors become adjacent. Return the most coins you can earn by bursting all the balloons in the best "
                "order.",
        "signature": "maxCoins(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 300", "0 <= nums[i] <= 100"],
        "examples": [
            {"input": {"nums": [2, 3, 4]},
             "explanation": "Bursting 3 first earns 2 * 3 * 4 = 24, then 2 earns 1 * 2 * 4 = 8, then 4 earns 4, for "
                            "36."},
            {"input": {"nums": [5]}, "explanation": "The only balloon earns 1 * 5 * 1 = 5."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                values = [1] + nums + [1]
                n = len(values)
                best = [[0] * n for _ in range(n)]
                for length in range(2, n):
                    for left in range(n - length):
                        right = left + length
                        best[left][right] = max(values[left] * values[k] * values[right] + best[left][k] + best[k][right]
                                                for k in range(left + 1, right))
                return best[0][n - 1]
        """,
        "brute": """
            from functools import lru_cache

            def solve(nums):
                @lru_cache(maxsize=None)
                def best(remaining):
                    if not remaining:
                        return 0
                    result = 0
                    for i in range(len(remaining)):
                        left = remaining[i - 1] if i > 0 else 1
                        right = remaining[i + 1] if i + 1 < len(remaining) else 1
                        result = max(result, left * remaining[i] * right + best(remaining[:i] + remaining[i + 1:]))
                    return result
                return best(tuple(nums))
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 6) for _ in range(rng.randint(1, 6))]}
        """,
        "brief": make_brief(
            "cb-burst-balloons", "Burst Balloons for the Most Coins",
            "Can the candidate find the interval DP by choosing the LAST balloon burst in a range, which makes the "
            "subproblems independent.",
            ["**Pads with 1s at both ends.**",
             "**Chooses the last balloon k burst between left and right** (exclusive): coins = v[left] x v[k] x "
             "v[right] + best(left, k) + best(k, right).",
             "**Explains why 'last' works and 'first' doesn't** (neighbors are fixed when k is last).",
             "**States O(n^3).**"],
            "greedy smallest-first; DP on the first balloon burst (dependent subproblems).",
            "a correct memoized interval DP.",
            "the 'last balloon' insight explained, bottom-up by length.",
            "Try every bursting order: O(n!).",
            "Interval DP choosing the last balloon in each range. O(n^3) time, O(n^2) space.",
            "One balloon; zeros; all equal values.",
            "(rarely asked) a memoized search with help.",
            "the interval DP with the 'last' hint.",
            "the interval DP unaided with the reasoning.",
        ),
    },
    {
        "slug": "cb-regular-expression-matching",
        "title": "Pattern Matching With . and *",
        "text": "Given a string s and a pattern p, return true if p matches all of s. In p, '.' matches any single "
                "character, and '*' matches zero or more copies of the element right before it. Every '*' in p follows "
                "a letter or '.'.",
        "signature": "isMatch(s: string, p: string) -> boolean",
        "constraints": ["1 <= s.length <= 20", "1 <= p.length <= 20", "s contains only lowercase letters",
                        "p contains lowercase letters, '.' and '*', and every '*' follows a letter or '.'"],
        "examples": [
            {"input": {"s": "abbc", "p": "ab*c"}, "explanation": "b* covers the two b's."},
            {"input": {"s": "ac", "p": "a.*d"}, "explanation": "The pattern must end with d, but s ends with c."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(s, p):
                if p[0] == '*' or '**' in p:
                    return 'a * does not follow a letter or a dot'
                return ''
        """,
        "solve": """
            def solve(s, p):
                m, n = len(s), len(p)
                match = [[False] * (n + 1) for _ in range(m + 1)]
                match[m][n] = True
                for i in range(m, -1, -1):
                    for j in range(n - 1, -1, -1):
                        first = i < m and p[j] in (s[i], '.')
                        if j + 1 < n and p[j + 1] == '*':
                            match[i][j] = match[i][j + 2] or (first and match[i + 1][j])
                        else:
                            match[i][j] = first and match[i + 1][j + 1]
                return match[0][0]
        """,
        "brute": """
            import re

            def solve(s, p):
                return re.fullmatch(p, s) is not None
        """,
        "random_input": """
            def random_input(rng):
                s = ''.join(rng.choice('ab') for _ in range(rng.randint(1, 6)))
                p = ''
                for _ in range(rng.randint(1, 5)):
                    p += rng.choice('ab.')
                    if rng.random() < 0.4:
                        p += '*'
                return {'s': s, 'p': p}
        """,
        "brief": make_brief(
            "cb-regular-expression-matching", "Pattern Matching With . and *",
            "Can the candidate set up the DP over (position in s, position in p), handling '*' as zero copies or "
            "one more copy.",
            ["**dp[i][j]: s[i:] matches p[j:].**",
             "**For x*: skip it (dp[i][j + 2]) or, if the current character matches x, consume one character "
             "(dp[i + 1][j]).**",
             "**Otherwise match one character** (letter or '.').",
             "**States O(m x n) time.**"],
            "greedy matching of '*'; treats '*' as matching any string by itself.",
            "a correct memoized recursion.",
            "the bottom-up DP with every transition explained.",
            "Recursive matching without memoization: exponential.",
            "DP over suffixes of s and p. O(m x n).",
            "Patterns that match the empty string (a*b*); '.*'; a trailing x* that must match zero copies.",
            "(rarely asked) recursion with help.",
            "the memoized recursion with hints.",
            "the DP unaided.",
        ),
    },
    {
        "slug": "cb-meeting-rooms-iii",
        "title": "Which Room Hosts the Most Meetings",
        "text": "There are n rooms numbered 0 to n - 1. meetings[i] = [start, end] is a meeting over the half-open time "
                "[start, end); all start times are different. Meetings are handled in order of start time: each takes "
                "the lowest-numbered free room. If no room is free, the meeting waits until a room frees up (the one "
                "that frees earliest, lowest number on ties) and then runs for its original length. Return the room "
                "that hosted the most meetings, the lowest-numbered one on ties.",
        "signature": "mostBooked(n: integer, meetings: list of pairs of integers [start, end]) -> integer",
        "constraints": ["1 <= n <= 100", "1 <= meetings.length <= 10^5", "0 <= start < end <= 5 * 10^5",
                        "All start times are different"],
        "examples": [
            {"input": {"n": 2, "meetings": [[0, 5], [1, 3], [2, 4], [6, 8]]},
             "explanation": "The meeting at 2 waits for room 1 at time 3, and the one at 6 takes room 0: each room "
                            "hosts two, so the lower number, 0, wins."},
            {"input": {"n": 2, "meetings": [[0, 10], [1, 2], [3, 4]]},
             "explanation": "Room 0 is busy until 10, so room 1 hosts the meetings at 1 and 3."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(n, meetings):
                starts = [s for s, e in meetings]
                return '' if len(set(starts)) == len(starts) else 'two meetings start at the same time'
        """,
        "solve": """
            import heapq

            def solve(n, meetings):
                free = list(range(n))
                busy = []  # (time free, room)
                counts = [0] * n
                for start, end in sorted(meetings):
                    while busy and busy[0][0] <= start:
                        heapq.heappush(free, heapq.heappop(busy)[1])
                    if free:
                        room = heapq.heappop(free)
                        heapq.heappush(busy, (end, room))
                    else:
                        time, room = heapq.heappop(busy)
                        heapq.heappush(busy, (time + end - start, room))
                    counts[room] += 1
                return counts.index(max(counts))
        """,
        "brute": """
            def solve(n, meetings):
                free_at = [0] * n
                counts = [0] * n
                for start, end in sorted(meetings):
                    ready = [r for r in range(n) if free_at[r] <= start]
                    if ready:
                        room = min(ready)
                        free_at[room] = end
                    else:
                        room = min(range(n), key=lambda r: (free_at[r], r))
                        free_at[room] += end - start
                    counts[room] += 1
                return counts.index(max(counts))
        """,
        "random_input": """
            def random_input(rng):
                starts = rng.sample(range(0, 15), rng.randint(1, 6))
                return {'n': rng.randint(1, 3), 'meetings': [[s, s + rng.randint(1, 6)] for s in starts]}
        """,
        "brief": make_brief(
            "cb-meeting-rooms-iii", "Which Room Hosts the Most Meetings",
            "Can the candidate simulate with two heaps: free rooms by number, and busy rooms by (free time, number), "
            "including delayed meetings.",
            ["**Processes meetings by start time.**",
             "**Releases rooms that are free by the start** into a min-heap of room numbers.",
             "**Delays a meeting** to the earliest-free room, keeping its duration.",
             "**Counts per room**, breaking ties by lowest number. O(m log n)."],
            "assigns rooms without delays; picks any free room instead of the lowest; loses the duration.",
            "a correct simulation, maybe with linear scans (O(m x n)).",
            "the two-heap simulation with delays and tie-breaking explained.",
            "Scan every room for each meeting: O(m x n).",
            "Two heaps (free rooms, busy rooms by end time). O(m log n).",
            "One room; all meetings overlapping; delays that chain.",
            "(rarely asked) a simulation with help.",
            "the simulation with linear scans.",
            "the two-heap simulation unaided.",
        ),
    },
    {
        "slug": "cb-minimum-interval-including-query",
        "title": "Smallest Interval Covering Each Query",
        "text": "intervals[i] = [left, right] is an inclusive interval of size right - left + 1. For each value q in "
                "queries, find the size of the smallest interval with left <= q <= right, or -1 if no interval contains "
                "q. Return the answers in the order of queries.",
        "signature": "minInterval(intervals: list of pairs of integers, queries: list of integers) -> list of integers",
        "constraints": ["1 <= intervals.length, queries.length <= 10^5", "1 <= left <= right <= 10^7",
                        "1 <= queries[j] <= 10^7"],
        "examples": [
            {"input": {"intervals": [[1, 3], [2, 8], [5, 5]], "queries": [2, 5, 9]},
             "explanation": "2 is in [1, 3] (size 3) and [2, 8] (size 7); 5 is in [5, 5] (size 1); nothing covers 9."},
            {"input": {"intervals": [[4, 4]], "queries": [4]}, "explanation": "[4, 4] has size 1."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(intervals, queries):
                ordered = sorted(intervals)
                answers, heap, i = {}, [], 0
                for q in sorted(set(queries)):
                    while i < len(ordered) and ordered[i][0] <= q:
                        left, right = ordered[i]
                        heapq.heappush(heap, (right - left + 1, right))
                        i += 1
                    while heap and heap[0][1] < q:
                        heapq.heappop(heap)
                    answers[q] = heap[0][0] if heap else -1
                return [answers[q] for q in queries]
        """,
        "brute": """
            def solve(intervals, queries):
                result = []
                for q in queries:
                    sizes = [r - l + 1 for l, r in intervals if l <= q <= r]
                    result.append(min(sizes) if sizes else -1)
                return result
        """,
        "random_input": """
            def random_input(rng):
                intervals = []
                for _ in range(rng.randint(1, 5)):
                    left = rng.randint(1, 10)
                    intervals.append([left, left + rng.randint(0, 5)])
                return {'intervals': intervals, 'queries': [rng.randint(1, 16) for _ in range(rng.randint(1, 5))]}
        """,
        "brief": make_brief(
            "cb-minimum-interval-including-query", "Smallest Interval Covering Each Query",
            "Can the candidate process queries offline in sorted order, adding intervals that have started to a "
            "min-heap by size and discarding those that have ended.",
            ["**Sorts intervals by left and queries by value** (remembering the original order).",
             "**Pushes intervals whose left <= q** into a heap keyed by size.",
             "**Pops intervals whose right < q** (lazy deletion), then the top is the answer.",
             "**States O((n + q) log n).**"],
            "checks every interval per query (O(n x q)); forgets to restore the query order.",
            "a correct but slow solution, or the offline heap with bugs fixed.",
            "the offline sweep with lazy deletion explained.",
            "For each query, scan every interval: O(n x q).",
            "Offline sweep over sorted queries with a size-keyed min-heap. O((n + q) log n).",
            "No covering interval (-1); repeated queries; nested intervals.",
            "(rarely asked) the brute force with understanding.",
            "the offline heap with hints.",
            "the offline heap unaided.",
        ),
    },
]
