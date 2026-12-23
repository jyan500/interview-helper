"""Batch 14: ten Medium problems (graphs and grids, one backtracking). See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

INF = 2147483647

LAND_DIAGRAM = """
    def diagram(grid):
        return '\\n'.join(' '.join('#' if cell else '.' for cell in row) for row in grid)
"""

PROBLEMS = [
    {
        "slug": "cb-partition-to-k-equal-sum-subsets",
        "title": "Split Into K Equal-Sum Groups",
        "text": "Given a list nums and an integer k, return true if nums can be divided into k non-empty groups with "
                "equal sums, using every value in exactly one group, and false otherwise.",
        "signature": "canSplitEqually(nums: list of integers, k: integer) -> boolean",
        "constraints": ["1 <= k <= nums.length <= 16", "1 <= nums[i] <= 10^4"],
        "examples": [
            {"input": {"nums": [2, 1, 4, 5, 6], "k": 3},
             "explanation": "The total is 18, and 6, 1 + 5 and 2 + 4 each make 6."},
            {"input": {"nums": [1, 2, 3, 4], "k": 3}, "explanation": "The total, 10, can't be split into 3 equal parts."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, k):
                total = sum(nums)
                if total % k:
                    return False
                target = total // k
                ordered = sorted(nums, reverse=True)
                if ordered[0] > target:
                    return False
                groups = [0] * k
                def place(i):
                    if i == len(ordered):
                        return True
                    tried = set()
                    for g in range(k):
                        if groups[g] + ordered[i] <= target and groups[g] not in tried:
                            tried.add(groups[g])
                            groups[g] += ordered[i]
                            if place(i + 1):
                                return True
                            groups[g] -= ordered[i]
                    return False
                return place(0)
        """,
        "brute": """
            from itertools import product

            def solve(nums, k):
                for assignment in product(range(k), repeat=len(nums)):
                    if len(set(assignment)) != k:
                        continue
                    sums = [0] * k
                    for value, g in zip(nums, assignment):
                        sums[g] += value
                    if len(set(sums)) == 1:
                        return True
                return False
        """,
        "random_input": """
            def random_input(rng):
                nums = [rng.randint(1, 5) for _ in range(rng.randint(1, 7))]
                return {'nums': nums, 'k': rng.randint(1, min(3, len(nums)))}
        """,
        "brief": make_brief(
            "cb-partition-to-k-equal-sum-subsets", "Split Into K Equal-Sum Groups",
            "Can the candidate write a pruned backtracking search (or bitmask DP) for a partition problem.",
            ["**Checks divisibility** and that no value exceeds the group target.",
             "**Places values largest first**, backtracking on overflow.",
             "**Prunes**: skip groups with the same current sum, stop when a value fails in an empty group.",
             "**Mentions bitmask DP** (O(2^n x n))."],
            "greedy filling; ignores that every value must be used; no pruning.",
            "correct backtracking with the divisibility check.",
            "backtracking with strong pruning, plus the bitmask DP alternative.",
            "Assign every value to one of k groups in all ways: O(k^n).",
            "Backtracking with sorting and symmetry pruning, or bitmask DP over subsets. O(2^n x n) for the DP.",
            "k = 1; a value larger than the target; all equal values.",
            "correct backtracking with help.",
            "backtracking with pruning.",
            "all of Mid plus the bitmask DP.",
        ),
    },
    {
        "slug": "cb-max-area-of-island",
        "title": "Largest Island",
        "text": "grid is a rectangle of cells where 1 is land and 0 is water. An island is a group of land cells "
                "connected through neighbors directly up, down, left or right. Return the number of cells in the "
                "largest island, or 0 if there is no land. In the pictures, # is land and . is water.",
        "signature": "maxIslandArea(grid: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 50", "grid[r][c] is 0 or 1"],
        "examples": [
            {"input": {"grid": [[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1], [0, 1, 1, 0]]},
             "explanation": "The island on the lower right has 5 cells; the one at the top left has 3."},
            {"input": {"grid": [[0, 0], [0, 0]]}, "explanation": "There is no land at all."},
        ],
        "compare": "exact",
        "diagram": LAND_DIAGRAM,
        "diagram_examples": [0],
        "solve": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                seen, best = set(), 0
                for r in range(rows):
                    for c in range(columns):
                        if grid[r][c] and (r, c) not in seen:
                            seen.add((r, c))
                            stack, size = [(r, c)], 0
                            while stack:
                                cr, cc = stack.pop()
                                size += 1
                                for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                                    if 0 <= nr < rows and 0 <= nc < columns and grid[nr][nc] and (nr, nc) not in seen:
                                        seen.add((nr, nc))
                                        stack.append((nr, nc))
                            best = max(best, size)
                return best
        """,
        "brute": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                parent = {(r, c): (r, c) for r in range(rows) for c in range(columns) if grid[r][c]}
                def find(cell):
                    while parent[cell] != cell:
                        cell = parent[cell]
                    return cell
                for r, c in list(parent):
                    for nr, nc in ((r + 1, c), (r, c + 1)):
                        if (nr, nc) in parent:
                            parent[find((r, c))] = find((nr, nc))
                sizes = {}
                for cell in parent:
                    root = find(cell)
                    sizes[root] = sizes.get(root, 0) + 1
                return max(sizes.values(), default=0)
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 5), rng.randint(1, 5)
                return {'grid': [[1 if rng.random() < 0.5 else 0 for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-max-area-of-island", "Largest Island",
            "Can the candidate flood-fill each island once and track its size.",
            ["**Flood-fills from each unvisited land cell**, counting cells.",
             "**Marks visited cells** so each is counted once.",
             "**Uses iterative DFS/BFS** to avoid deep recursion on a big island.",
             "**States O(rows x columns).**"],
            "counts islands instead of sizes; double counts cells; includes diagonals.",
            "a correct flood fill with sizes.",
            "a clean flood fill with the recursion concern and union-find mentioned.",
            "Union-find over land cells, then the largest set: near O(rows x columns).",
            "Flood fill each island, keeping the largest size. O(rows x columns).",
            "No land (0); all land; diagonal-only neighbors (separate islands).",
            "a correct flood fill.",
            "the flood fill unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-islands-and-treasure",
        "title": "Distance to the Nearest Gate",
        "text": f"In grid, -1 is a wall, 0 is a gate, and {INF} is an empty room. Fill every empty room with the number "
                "of steps to its nearest gate, moving up, down, left or right through rooms and gates but never "
                f"through walls. A room that can't reach any gate keeps {INF}. Return the grid. In the pictures, # is "
                "a wall, G a gate and . an empty room.",
        "signature": "fillDistances(grid: list of lists of integers) -> list of lists of integers",
        "constraints": ["1 <= rows, columns <= 100", f"grid[r][c] is -1, 0 or {INF}"],
        "examples": [
            {"input": {"grid": [[INF, -1, 0], [INF, INF, INF], [0, -1, INF]]},
             "explanation": "Each room counts steps to whichever gate is closer, going around the walls."},
            {"input": {"grid": [[0, INF, -1, INF]]},
             "explanation": "The second cell is 1 step from the gate, and the wall cuts the last room off."},
        ],
        "compare": "exact",
        "check_input": f"""
            def check_input(grid):
                return '' if all(cell in (-1, 0, {INF}) for row in grid for cell in row) else 'bad cell value'
        """,
        "diagram": f"""
            def diagram(grid):
                symbols = {{-1: '#', 0: 'G', {INF}: '.'}}
                return '\\n'.join(' '.join(symbols[cell] for cell in row) for row in grid)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            from collections import deque

            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                result = [list(row) for row in grid]
                queue = deque((r, c) for r in range(rows) for c in range(columns) if grid[r][c] == 0)
                while queue:
                    r, c = queue.popleft()
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < rows and 0 <= nc < columns and result[nr][nc] == 2147483647:
                            result[nr][nc] = result[r][c] + 1
                            queue.append((nr, nc))
                return result
        """,
        "brute": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                result = [list(row) for row in grid]
                for r in range(rows):
                    for c in range(columns):
                        if grid[r][c] != 2147483647:
                            continue
                        distance = {(r, c): 0}
                        frontier = [(r, c)]
                        best = None
                        while frontier and best is None:
                            next_frontier = []
                            for cr, cc in frontier:
                                if grid[cr][cc] == 0:
                                    best = distance[(cr, cc)]
                                    break
                                for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                                    if 0 <= nr < rows and 0 <= nc < columns and grid[nr][nc] != -1 \\
                                            and (nr, nc) not in distance:
                                        distance[(nr, nc)] = distance[(cr, cc)] + 1
                                        next_frontier.append((nr, nc))
                            frontier = next_frontier
                        if best is not None:
                            result[r][c] = best
                return result
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'grid': [[rng.choice((-1, 0, 2147483647, 2147483647)) for _ in range(columns)]
                                 for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-islands-and-treasure", "Distance to the Nearest Gate",
            "Can the candidate use multi-source BFS from all gates at once so each room gets its nearest distance "
            "in one pass.",
            ["**Starts BFS from every gate simultaneously.**",
             "**Writes each room's distance the first time BFS reaches it** (which is the shortest).",
             "**Leaves unreachable rooms untouched** and never passes through walls.",
             "**States O(rows x columns).**"],
            "BFS from each room separately (O((rows x columns)^2)); DFS that writes non-shortest distances.",
            "a correct multi-source BFS.",
            "multi-source BFS with the reason first-visit is shortest.",
            "BFS from every room to its nearest gate: O((rows x columns)^2).",
            "Multi-source BFS from all gates. O(rows x columns).",
            "No gates; rooms walled off; a grid of only gates.",
            "a correct BFS, maybe per room.",
            "multi-source BFS unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-surrounded-regions",
        "title": "Capture Surrounded Regions",
        "text": "board is a grid of \"X\" and \"O\". A region is a group of \"O\" cells connected up, down, left or right. "
                "Flip every region that does not touch the board's edge to \"X\"; regions with a cell on the edge stay. "
                "Return the board.",
        "signature": "captureRegions(board: list of lists of characters) -> list of lists of characters",
        "constraints": ["1 <= rows, columns <= 200", "Each cell is \"X\" or \"O\""],
        "examples": [
            {"input": {"board": [["X", "X", "X", "X"], ["X", "O", "X", "X"], ["X", "X", "O", "O"],
                                 ["X", "O", "X", "X"]]},
             "explanation": "The O in the second row is enclosed and flips; the others reach the edge and stay."},
            {"input": {"board": [["O"]]}, "explanation": "The single O is on the edge, so it stays."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(board):
                return draw_grid(board)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(board):
                rows, columns = len(board), len(board[0])
                result = [list(row) for row in board]
                safe = set()
                stack = [(r, c) for r in range(rows) for c in range(columns)
                         if (r in (0, rows - 1) or c in (0, columns - 1)) and board[r][c] == 'O']
                safe.update(stack)
                while stack:
                    r, c = stack.pop()
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < rows and 0 <= nc < columns and board[nr][nc] == 'O' and (nr, nc) not in safe:
                            safe.add((nr, nc))
                            stack.append((nr, nc))
                for r in range(rows):
                    for c in range(columns):
                        if result[r][c] == 'O' and (r, c) not in safe:
                            result[r][c] = 'X'
                return result
        """,
        "brute": """
            def solve(board):
                rows, columns = len(board), len(board[0])
                result = [list(row) for row in board]
                seen = set()
                for r in range(rows):
                    for c in range(columns):
                        if board[r][c] != 'O' or (r, c) in seen:
                            continue
                        region, stack = [(r, c)], [(r, c)]
                        seen.add((r, c))
                        while stack:
                            cr, cc = stack.pop()
                            for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                                if 0 <= nr < rows and 0 <= nc < columns and board[nr][nc] == 'O' and (nr, nc) not in seen:
                                    seen.add((nr, nc))
                                    region.append((nr, nc))
                                    stack.append((nr, nc))
                        if not any(cr in (0, rows - 1) or cc in (0, columns - 1) for cr, cc in region):
                            for cr, cc in region:
                                result[cr][cc] = 'X'
                return result
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 5), rng.randint(1, 5)
                return {'board': [[rng.choice('XXO') for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-surrounded-regions", "Capture Surrounded Regions",
            "Can the candidate invert the problem: mark everything reachable from the edge as safe, then flip the "
            "rest.",
            ["**Flood-fills from edge 'O' cells** to mark safe regions.",
             "**Flips every unmarked 'O'.**",
             "**Explains why starting from the edge is simpler** than testing each region.",
             "**States O(rows x columns).**"],
            "flips any 'O' with 'X' neighbors; misses regions that reach the edge through a path.",
            "a correct region-by-region or edge flood fill.",
            "the edge-first flood fill with the reasoning.",
            "Flood-fill each region and flip it if none of its cells is on the edge: O(rows x columns).",
            "Flood fill from edge 'O' cells, then flip the unmarked ones. O(rows x columns).",
            "All 'O'; all 'X'; a one-row board; a region touching the edge only at a corner.",
            "a correct flood fill.",
            "the edge-first approach unaided.",
            "all of Mid quickly, plus union-find as an alternative.",
        ),
    },
    {
        "slug": "cb-open-the-lock",
        "title": "Open a Combination Lock",
        "text": "A lock has four wheels, each showing a digit from 0 to 9, and starts at \"0000\". One move turns one "
                "wheel one step up or down, wrapping between 9 and 0. If the lock ever shows a combination in "
                "deadends, it jams. Return the fewest moves to reach target without jamming, or -1 if it's "
                "impossible (including when \"0000\" itself is a dead end).",
        "signature": "openLock(deadends: list of strings, target: string) -> integer",
        "constraints": ["1 <= deadends.length <= 500", "Every combination has exactly 4 digits",
                        "target is not in deadends"],
        "examples": [
            {"input": {"deadends": ["0100", "1000", "0010"], "target": "1100"},
             "explanation": "Both direct first steps toward 1100 are dead ends, so the shortest route detours "
                            "through the last wheel."},
            {"input": {"deadends": ["0000"], "target": "1111"}, "explanation": "The lock starts on a dead end."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(deadends, target):
                return '' if target not in deadends else 'target is a dead end'
        """,
        "solve": """
            from collections import deque

            def solve(deadends, target):
                blocked = set(deadends)
                if '0000' in blocked:
                    return -1
                queue, seen = deque([('0000', 0)]), {'0000'}
                while queue:
                    combo, moves = queue.popleft()
                    if combo == target:
                        return moves
                    for i in range(4):
                        digit = int(combo[i])
                        for step in (1, -1):
                            nxt = combo[:i] + str((digit + step) % 10) + combo[i + 1:]
                            if nxt not in blocked and nxt not in seen:
                                seen.add(nxt)
                                queue.append((nxt, moves + 1))
                return -1
        """,
        "brute": """
            def solve(deadends, target):
                blocked = set(deadends)
                if '0000' in blocked:
                    return -1
                distance = {'0000': 0}
                frontier = ['0000']
                while frontier:
                    if target in distance:
                        return distance[target]
                    next_frontier = []
                    for combo in frontier:
                        for i in range(4):
                            for step in (1, 9):
                                nxt = combo[:i] + str((int(combo[i]) + step) % 10) + combo[i + 1:]
                                if nxt not in blocked and nxt not in distance:
                                    distance[nxt] = distance[combo] + 1
                                    next_frontier.append(nxt)
                    frontier = next_frontier
                return distance.get(target, -1)
        """,
        "random_input": """
            def random_input(rng):
                def combo():
                    return ''.join(rng.choice('0019') for _ in range(4))
                target = combo()
                deadends = list({combo() for _ in range(rng.randint(1, 8))} - {target})
                return {'deadends': deadends or ['5555'], 'target': target}
        """,
        "brief": make_brief(
            "cb-open-the-lock", "Open a Combination Lock",
            "Can the candidate model combinations as graph nodes with 8 neighbors each and run BFS with dead ends "
            "removed.",
            ["**BFS from '0000'** over combinations, 8 neighbors each (4 wheels x up/down) with wraparound.",
             "**Treats dead ends as removed nodes**, including the start.",
             "**Marks visited when enqueued.**",
             "**States O(10^4 x 8)** and mentions bidirectional BFS."],
            "DFS for shortest path; forgets wraparound; doesn't check '0000'.",
            "a correct BFS.",
            "BFS with the edge cases and a bidirectional variant discussed.",
            "BFS level by level over all combinations.",
            "BFS from '0000' skipping dead ends. O(10^4) states.",
            "'0000' as a dead end; target '0000' (0 moves); targets needing wraparound.",
            "a correct BFS with help modeling the graph.",
            "BFS unaided.",
            "all of Mid plus bidirectional BFS.",
        ),
    },
    {
        "slug": "cb-valid-tree",
        "title": "Do the Edges Form a Tree",
        "text": "There are n nodes labeled 0 to n - 1 and a list of undirected edges. Return true if the edges make a "
                "tree (all nodes connected, with no cycle), and false otherwise.",
        "signature": "isValidTree(n: integer, edges: list of pairs of integers [a, b]) -> boolean",
        "constraints": ["1 <= n <= 2000", "0 <= edges.length <= 5000", "0 <= a, b < n and a != b",
                        "No edge appears twice"],
        "examples": [
            {"input": {"n": 4, "edges": [[0, 1], [1, 2], [2, 3]]}, "explanation": "A connected chain with no cycle."},
            {"input": {"n": 4, "edges": [[0, 1], [1, 2], [2, 0]]},
             "explanation": "0, 1 and 2 form a cycle, and node 3 isn't connected."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n, edges):
                if len(edges) != n - 1:
                    return False
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        parent[x] = parent[parent[x]]
                        x = parent[x]
                    return x
                for a, b in edges:
                    ra, rb = find(a), find(b)
                    if ra == rb:
                        return False
                    parent[ra] = rb
                return True
        """,
        "brute": """
            def solve(n, edges):
                neighbors = {i: [] for i in range(n)}
                for a, b in edges:
                    neighbors[a].append(b)
                    neighbors[b].append(a)
                seen, stack = {0}, [0]
                while stack:
                    node = stack.pop()
                    for other in neighbors[node]:
                        if other not in seen:
                            seen.add(other)
                            stack.append(other)
                return len(seen) == n and len(edges) == n - 1
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 6)
                pairs = [[a, b] for a in range(n) for b in range(a + 1, n)]
                if rng.random() < 0.5 and n > 1:
                    edges = [[rng.randrange(i), i] for i in range(1, n)]
                    if rng.random() < 0.4 and len(edges) < len(pairs):
                        extra = [p for p in pairs if p not in edges]
                        edges.append(rng.choice(extra))
                else:
                    edges = rng.sample(pairs, rng.randint(0, len(pairs)))
                rng.shuffle(edges)
                return {'n': n, 'edges': edges}
        """,
        "brief": make_brief(
            "cb-valid-tree", "Do the Edges Form a Tree",
            "Can the candidate state the tree conditions (n - 1 edges and connected, or no cycle) and check them "
            "with union-find or a traversal.",
            ["**Knows a tree has exactly n - 1 edges** and is connected (or acyclic).",
             "**Uses union-find to detect a cycle**, or DFS/BFS checking connectivity.",
             "**Handles undirected cycle detection correctly** (ignoring the edge back to the parent).",
             "**States O(n + edges)** (near-linear with union-find)."],
            "checks only acyclicity or only connectivity; treats the parent edge as a cycle.",
            "a correct union-find or traversal solution.",
            "the n - 1 edge shortcut plus union-find, with both conditions explained.",
            "Traverse from node 0 and check that all nodes are reached and there are n - 1 edges.",
            "Edge count check plus union-find cycle detection. Near O(n + edges).",
            "n = 1 with no edges (true); disconnected forests; a single cycle.",
            "a correct traversal with help.",
            "union-find or traversal unaided.",
            "all of Mid quickly, with path compression and union by rank.",
        ),
    },
    {
        "slug": "cb-course-schedule-iv",
        "title": "Prerequisite Queries",
        "text": "There are n courses labeled 0 to n - 1. Each pair [a, b] in prerequisites means course a must be taken "
                "before course b. A course u is a prerequisite of v if u must come before v directly or through a "
                "chain of prerequisites. For each query [u, v], answer whether u is a prerequisite of v. Return the "
                "answers in order.",
        "signature": "checkPrerequisites(n: integer, prerequisites: list of pairs of integers [a, b], queries: list of "
                     "pairs of integers [u, v]) -> list of booleans",
        "constraints": ["2 <= n <= 100", "0 <= prerequisites.length <= n(n - 1)/2", "There are no cycles",
                        "1 <= queries.length <= 10^4", "u != v in every query"],
        "examples": [
            {"input": {"n": 3, "prerequisites": [[0, 1], [1, 2]], "queries": [[0, 2], [2, 0]]},
             "explanation": "0 comes before 1, which comes before 2, so 0 is a prerequisite of 2 but not the reverse."},
            {"input": {"n": 2, "prerequisites": [], "queries": [[1, 0]]}, "explanation": "There are no prerequisites."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(n, prerequisites, queries):
                needs = {i: [] for i in range(n)}
                for a, b in prerequisites:
                    needs[a].append(b)
                state = {}
                def has_cycle(node):
                    state[node] = 1
                    for nxt in needs[node]:
                        if state.get(nxt) == 1 or (nxt not in state and has_cycle(nxt)):
                            return True
                    state[node] = 2
                    return False
                if any(node not in state and has_cycle(node) for node in range(n)):
                    return 'prerequisites have a cycle'
                return ''
        """,
        "solve": """
            def solve(n, prerequisites, queries):
                reach = [[False] * n for _ in range(n)]
                for a, b in prerequisites:
                    reach[a][b] = True
                for middle in range(n):
                    for a in range(n):
                        if reach[a][middle]:
                            for b in range(n):
                                if reach[middle][b]:
                                    reach[a][b] = True
                return [reach[u][v] for u, v in queries]
        """,
        "brute": """
            def solve(n, prerequisites, queries):
                after = {i: [] for i in range(n)}
                for a, b in prerequisites:
                    after[a].append(b)
                answers = []
                for u, v in queries:
                    seen, stack = {u}, [u]
                    while stack:
                        node = stack.pop()
                        for nxt in after[node]:
                            if nxt not in seen:
                                seen.add(nxt)
                                stack.append(nxt)
                    answers.append(v in seen and v != u)
                return answers
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(2, 6)
                pairs = [[a, b] for a in range(n) for b in range(a + 1, n)]
                prerequisites = rng.sample(pairs, rng.randint(0, len(pairs)))
                relabel = list(range(n))
                rng.shuffle(relabel)
                prerequisites = [[relabel[a], relabel[b]] for a, b in prerequisites]
                queries = []
                for _ in range(rng.randint(1, 5)):
                    u, v = rng.sample(range(n), 2)
                    queries.append([u, v])
                return {'n': n, 'prerequisites': prerequisites, 'queries': queries}
        """,
        "brief": make_brief(
            "cb-course-schedule-iv", "Prerequisite Queries",
            "Can the candidate precompute reachability (transitive closure) once so many queries are O(1).",
            ["**Precomputes reachability**: Floyd-Warshall style closure (O(n^3)) or a DFS/BFS from each node "
             "(O(n x (n + edges))).",
             "**Answers each query from the table** in O(1).",
             "**Explains why per-query search is slower** with 10^4 queries.",
             "**Gets the edge direction right** (a before b)."],
            "only direct prerequisites; a fresh search per query without discussing cost.",
            "a correct closure or per-node traversal.",
            "the closure with a cost comparison against per-query search.",
            "A DFS per query: O(queries x (n + edges)).",
            "Transitive closure, then O(1) per query. O(n^3) or O(n x (n + edges)) precomputation.",
            "No prerequisites; long chains; queries in the reverse direction.",
            "per-query search, then precomputation with a hint.",
            "precomputed reachability unaided.",
            "all of Mid with the trade-offs and topological-order alternatives.",
        ),
    },
    {
        "slug": "cb-count-connected-components",
        "title": "Count Connected Groups",
        "text": "There are n nodes labeled 0 to n - 1 and a list of undirected edges. Return the number of connected "
                "components: groups of nodes linked to each other directly or through other nodes. A node with no "
                "edges is a group by itself.",
        "signature": "countComponents(n: integer, edges: list of pairs of integers [a, b]) -> integer",
        "constraints": ["1 <= n <= 2000", "0 <= edges.length <= 5000", "0 <= a, b < n and a != b",
                        "No edge appears twice"],
        "examples": [
            {"input": {"n": 6, "edges": [[0, 1], [2, 3], [3, 4]]},
             "explanation": "The groups are 0 and 1, then 2, 3 and 4, then 5 alone."},
            {"input": {"n": 3, "edges": []}, "explanation": "With no edges, every node is its own group."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n, edges):
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        parent[x] = parent[parent[x]]
                        x = parent[x]
                    return x
                groups = n
                for a, b in edges:
                    ra, rb = find(a), find(b)
                    if ra != rb:
                        parent[ra] = rb
                        groups -= 1
                return groups
        """,
        "brute": """
            def solve(n, edges):
                neighbors = {i: [] for i in range(n)}
                for a, b in edges:
                    neighbors[a].append(b)
                    neighbors[b].append(a)
                seen, groups = set(), 0
                for start in range(n):
                    if start in seen:
                        continue
                    groups += 1
                    seen.add(start)
                    stack = [start]
                    while stack:
                        node = stack.pop()
                        for other in neighbors[node]:
                            if other not in seen:
                                seen.add(other)
                                stack.append(other)
                return groups
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 7)
                pairs = [[a, b] for a in range(n) for b in range(a + 1, n)]
                return {'n': n, 'edges': rng.sample(pairs, rng.randint(0, min(len(pairs), 6)))}
        """,
        "brief": make_brief(
            "cb-count-connected-components", "Count Connected Groups",
            "Can the candidate count components with union-find or repeated traversal.",
            ["**Union-find**: start with n groups and subtract one for every successful union.",
             "**Or DFS/BFS from each unvisited node**, counting starts.",
             "**Includes isolated nodes.**",
             "**States complexity** (near-linear with path compression)."],
            "counts edges; forgets isolated nodes.",
            "a correct union-find or traversal.",
            "both approaches with path compression and union by rank explained.",
            "Traverse from every unvisited node: O(n + edges).",
            "Union-find with path compression. Near O(n + edges).",
            "No edges; a fully connected graph; isolated nodes.",
            "a correct traversal.",
            "union-find or traversal unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-redundant-connection",
        "title": "Find the Extra Edge",
        "text": "A tree with n nodes labeled 1 to n had one extra undirected edge added, between two different nodes "
                "that weren't already connected directly. Given the resulting list of edges, return an edge that can "
                "be removed so the rest forms a tree. If several edges would work, return the one that appears last "
                "in edges.",
        "signature": "extraEdge(edges: list of pairs of integers [a, b]) -> pair of integers",
        "constraints": ["3 <= n == edges.length <= 1000", "1 <= a < b <= n",
                        "The edges are a tree on n nodes plus one more edge, and no edge repeats"],
        "examples": [
            {"input": {"edges": [[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]},
             "explanation": "1, 2, 3 and 4 form a cycle, and [1, 4] is the last of its edges in the list."},
            {"input": {"edges": [[2, 3], [1, 2], [1, 3]]},
             "explanation": "All three edges form the cycle, and [1, 3] comes last."},
        ],
        "compare": "exact",
        "solve": """
            def solve(edges):
                parent = list(range(len(edges) + 1))
                def find(x):
                    while parent[x] != x:
                        parent[x] = parent[parent[x]]
                        x = parent[x]
                    return x
                for a, b in edges:
                    ra, rb = find(a), find(b)
                    if ra == rb:
                        return [a, b]
                    parent[ra] = rb
        """,
        "brute": """
            def solve(edges):
                n = len(edges)
                for skip in range(n - 1, -1, -1):
                    kept = [e for i, e in enumerate(edges) if i != skip]
                    neighbors = {i: [] for i in range(1, n + 1)}
                    for a, b in kept:
                        neighbors[a].append(b)
                        neighbors[b].append(a)
                    seen, stack = {1}, [1]
                    while stack:
                        node = stack.pop()
                        for other in neighbors[node]:
                            if other not in seen:
                                seen.add(other)
                                stack.append(other)
                    if len(seen) == n:
                        return edges[skip]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(3, 7)
                labels = list(range(1, n + 1))
                rng.shuffle(labels)
                edges = [sorted([labels[rng.randrange(i)], labels[i]]) for i in range(1, n)]
                missing = [[a, b] for a in range(1, n + 1) for b in range(a + 1, n + 1) if [a, b] not in edges]
                edges.append(rng.choice(missing))
                rng.shuffle(edges)
                return {'edges': edges}
        """,
        "brief": make_brief(
            "cb-redundant-connection", "Find the Extra Edge",
            "Can the candidate use union-find to find the first edge that closes a cycle, and see why that is also "
            "the last cycle edge in input order.",
            ["**Unions edges in order** and returns the first edge whose endpoints are already connected.",
             "**Explains why that edge satisfies 'last in the input'** among the cycle's edges.",
             "**Uses path compression.** States near O(n)."],
            "removes edges one at a time and re-checks connectivity (O(n^2)) without improvement.",
            "a correct union-find.",
            "union-find with the 'last occurrence' argument.",
            "Try removing each edge from the end and test whether the rest is a tree: O(n^2).",
            "Union-find in input order; the first edge joining an already connected pair. Near O(n).",
            "A cycle through all nodes; the extra edge first in the list; small n.",
            "a correct but slower solution, or union-find with a hint.",
            "union-find unaided.",
            "all of Mid plus the directed-graph variant.",
        ),
    },
    {
        "slug": "cb-evaluate-division",
        "title": "Evaluate Division Queries",
        "text": "Each equations[i] = [a, b] with values[i] = v means a / b = v, where a and b are variable names. For each "
                "query [c, d], return the value of c / d if the equations determine it, or -1.0 if they don't "
                "(including when c or d never appears in the equations). Return the answers in order, each rounded "
                "to 5 decimal places.",
        "signature": "calcEquation(equations: list of pairs of strings, values: list of numbers, queries: list of "
                     "pairs of strings) -> list of numbers",
        "constraints": ["1 <= equations.length <= 20", "values.length == equations.length",
                        "0.0 < values[i] <= 20.0", "1 <= queries.length <= 20",
                        "Variable names are short strings of lowercase letters and digits",
                        "The equations never contradict each other"],
        "examples": [
            {"input": {"equations": [["x", "y"], ["y", "z"]], "values": [4.0, 0.5],
                       "queries": [["x", "z"], ["z", "x"], ["x", "w"]]},
             "explanation": "x / z = (x / y) * (y / z) = 4 * 0.5 = 2, z / x is its inverse, and w never appears."},
            {"input": {"equations": [["p", "q"]], "values": [3.0], "queries": [["q", "p"], ["p", "p"]]},
             "explanation": "q / p is 1 / 3, rounded to 0.33333, and p / p is 1."},
        ],
        "compare": "exact",
        "solve": """
            from collections import deque

            def solve(equations, values, queries):
                edges = {}
                for (a, b), value in zip(equations, values):
                    edges.setdefault(a, []).append((b, value))
                    edges.setdefault(b, []).append((a, 1 / value))
                answers = []
                for c, d in queries:
                    if c not in edges or d not in edges:
                        answers.append(-1.0)
                        continue
                    found = -1.0
                    queue, seen = deque([(c, 1.0)]), {c}
                    while queue:
                        node, product = queue.popleft()
                        if node == d:
                            found = product
                            break
                        for nxt, value in edges[node]:
                            if nxt not in seen:
                                seen.add(nxt)
                                queue.append((nxt, product * value))
                    answers.append(round(found, 5))
                return answers
        """,
        "brute": """
            def solve(equations, values, queries):
                names = sorted({name for pair in equations for name in pair})
                ratio = {(a, a): 1.0 for a in names}
                for (a, b), value in zip(equations, values):
                    ratio[(a, b)] = value
                    ratio[(b, a)] = 1 / value
                for middle in names:
                    for a in names:
                        for b in names:
                            if (a, middle) in ratio and (middle, b) in ratio and (a, b) not in ratio:
                                ratio[(a, b)] = ratio[(a, middle)] * ratio[(middle, b)]
                return [round(ratio.get((c, d), -1.0), 5) for c, d in queries]
        """,
        "random_input": """
            def random_input(rng):
                names = ['a', 'b', 'c', 'd', 'e']
                weight = {name: rng.choice([1, 2, 3, 4, 6]) for name in names}
                equations, values = [], []
                for _ in range(rng.randint(1, 4)):
                    a, b = rng.sample(names, 2)
                    equations.append([a, b])
                    values.append(weight[a] / weight[b])
                queries = [[rng.choice(names + ['z']), rng.choice(names + ['z'])] for _ in range(rng.randint(1, 4))]
                return {'equations': equations, 'values': values, 'queries': queries}
        """,
        "brief": make_brief(
            "cb-evaluate-division", "Evaluate Division Queries",
            "Can the candidate model ratios as a weighted graph (a / b = v gives edges a->b with v and b->a with "
            "1/v) and answer queries by multiplying along a path.",
            ["**Builds the weighted graph** with both directions.",
             "**Answers each query with BFS/DFS**, multiplying weights along the path.",
             "**Handles unknown variables** (-1.0) and x / x for known x (1.0).",
             "**Mentions weighted union-find** or precomputed closure for many queries."],
            "only direct equations; treats unknown x / x as 1.0; loses the inverse edges.",
            "a correct graph search per query.",
            "the graph search plus weighted union-find, with the edge cases right.",
            "Floyd-Warshall-style closure of all known ratios: O(V^3).",
            "Weighted graph with BFS per query: O(queries x (V + E)); or weighted union-find.",
            "Unknown variables; x / x; disconnected groups of variables.",
            "a correct search with help building the graph.",
            "the graph search unaided.",
            "all of Mid plus weighted union-find.",
        ),
    },
]
