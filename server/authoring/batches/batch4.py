"""Batch 4: ten Medium problems. See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

LAND_DIAGRAM = """
    def diagram(grid):
        return '\\n'.join(' '.join('#' if cell else '.' for cell in row) for row in grid)
"""

PROBLEMS = [
    {
        "slug": "cb-eating-bananas",
        "title": "Slowest Eating Speed",
        "text": "piles[i] is the number of bananas in pile i, and you have h hours. Each hour you pick one pile and "
                "eat up to k bananas from it; if the pile has fewer than k left, you finish it and eat nothing more "
                "that hour. Return the smallest whole number k that lets you finish every pile within h hours.",
        "signature": "minEatingSpeed(piles: list of integers, h: integer) -> integer",
        "constraints": ["1 <= piles.length <= 10^4", "piles.length <= h <= 10^9", "1 <= piles[i] <= 10^9"],
        "examples": [
            {"input": {"piles": [3, 6, 7, 11], "h": 8},
             "explanation": "At 4 per hour the piles take 1 + 2 + 2 + 3 = 8 hours; at 3 they would take 10."},
            {"input": {"piles": [30, 11, 23, 4, 20], "h": 5},
             "explanation": "Five piles in five hours means one hour per pile, so k must cover the largest pile, "
                            "30."},
        ],
        "compare": "exact",
        "solve": """
            def solve(piles, h):
                def hours(k):
                    return sum((pile + k - 1) // k for pile in piles)
                low, high = 1, max(piles)
                while low < high:
                    middle = (low + high) // 2
                    if hours(middle) <= h:
                        high = middle
                    else:
                        low = middle + 1
                return low
        """,
        "brute": """
            def solve(piles, h):
                k = 1
                while sum((pile + k - 1) // k for pile in piles) > h:
                    k += 1
                return k
        """,
        "random_input": """
            def random_input(rng):
                piles = [rng.randint(1, 30) for _ in range(rng.randint(1, 5))]
                return {'piles': piles, 'h': rng.randint(len(piles), len(piles) + 10)}
        """,
        "brief": make_brief(
            "cb-eating-bananas", "Slowest Eating Speed",
            "Can the candidate binary search over the answer: notice that 'can finish at speed k' is monotonic in "
            "k, and search the range of speeds instead of the input.",
            ["**Writes the feasibility check**: hours(k) = sum of ceil(pile / k), compared with h.",
             "**Argues monotonicity** (a faster speed never takes longer) to justify binary search.",
             "**Bounds the search** from 1 to max(piles) and finds the smallest feasible k.",
             "**States O(n log max(piles)) time** and uses integer ceiling division."],
            "tries speeds one by one with no bound; uses average-based formulas; floating-point ceiling errors.",
            "a correct binary search on k with the feasibility check and complexity.",
            "binary search with the monotonicity argument, correct bounds, and a note on large values.",
            "Try k = 1, 2, 3, ... until feasible: O(n x max(piles)).",
            "Binary search k in [1, max(piles)] for the smallest k with hours(k) <= h. O(n log max(piles)).",
            "h equal to the number of piles (answer max(piles)); a single pile; very large h (answer 1).",
            "binary search on the answer after a hint.",
            "the search on the answer unaided with correct bounds.",
            "all of Mid, naming the 'search the answer space' pattern and other problems it solves.",
        ),
    },
    {
        "slug": "cb-find-target-in-rotated-sorted-array",
        "title": "Search a Rotated Sorted List",
        "text": "nums was sorted in increasing order with no duplicates, then rotated: some number of elements from "
                "its start (possibly none) were moved, in order, to its end. Given nums and a target, return the "
                "index of target in nums, or -1 if it is not there. Your solution must run in O(log n) time.",
        "signature": "searchRotated(nums: list of integers, target: integer) -> integer",
        "constraints": ["1 <= nums.length <= 5000", "-10^4 <= nums[i], target <= 10^4", "All values are different"],
        "examples": [
            {"input": {"nums": [4, 5, 6, 7, 0, 1, 2], "target": 0}, "explanation": "0 is at index 4."},
            {"input": {"nums": [4, 5, 6, 7, 0, 1, 2], "target": 3}, "explanation": "3 is not in the list."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, target):
                low, high = 0, len(nums) - 1
                while low <= high:
                    middle = (low + high) // 2
                    if nums[middle] == target:
                        return middle
                    if nums[low] <= nums[middle]:
                        if nums[low] <= target < nums[middle]:
                            high = middle - 1
                        else:
                            low = middle + 1
                    else:
                        if nums[middle] < target <= nums[high]:
                            low = middle + 1
                        else:
                            high = middle - 1
                return -1
        """,
        "brute": """
            def solve(nums, target):
                return nums.index(target) if target in nums else -1
        """,
        "random_input": """
            def random_input(rng):
                values = sorted(rng.sample(range(-10, 10), rng.randint(1, 8)))
                shift = rng.randrange(len(values))
                return {'nums': values[shift:] + values[:shift], 'target': rng.randint(-11, 11)}
        """,
        "brief": make_brief(
            "cb-find-target-in-rotated-sorted-array", "Search a Rotated Sorted List",
            "Can the candidate adapt binary search to a broken order: at every step one half is sorted, and the "
            "target's range tells which half to keep.",
            ["**Identifies the sorted half** by comparing nums[low] with nums[middle].",
             "**Checks whether the target lies inside that sorted half's range** and moves the bounds accordingly.",
             "**Handles the unrotated case** and two-element ranges correctly (the <= in nums[low] <= nums[middle]).",
             "**States O(log n) time and O(1) space**; may alternatively find the pivot first, then search."],
            "a linear scan; or a binary search that ignores the rotation; off-by-one on tiny ranges.",
            "a correct one-pass rotated binary search or pivot-then-search, complexity stated.",
            "the one-pass version with a clear invariant, edge cases traced, and the duplicates variant discussed.",
            "Scan for the target: O(n).",
            "Binary search choosing the sorted half each step. O(log n) time, O(1) space.",
            "No rotation; rotation by n - 1; target at the pivot; one or two elements.",
            "a working version, possibly pivot-then-search with help.",
            "the one-pass version unaided with edge cases.",
            "all of Mid quickly, and explains why duplicates break the O(log n) bound.",
        ),
    },
    {
        "slug": "cb-count-number-of-islands",
        "title": "Count the Islands",
        "text": "grid is a rectangle of cells where 1 is land and 0 is water. An island is a group of land cells "
                "connected through neighbors directly up, down, left or right (not diagonally). Return the number "
                "of islands. In the pictures, # is land and . is water.",
        "signature": "countIslands(grid: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 300", "grid[r][c] is 0 or 1"],
        "examples": [
            {"input": {"grid": [[1, 1, 1, 1, 0], [1, 1, 0, 1, 0], [1, 1, 0, 0, 0], [0, 0, 0, 0, 0]]},
             "explanation": "All the land cells connect into one island."},
            {"input": {"grid": [[1, 1, 0, 0, 0], [1, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 1]]},
             "explanation": "The top-left block, the single cell in the middle and the bottom-right pair are "
                            "separate."},
        ],
        "compare": "exact",
        "diagram": LAND_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                seen = set()
                count = 0
                for r in range(rows):
                    for c in range(columns):
                        if grid[r][c] == 1 and (r, c) not in seen:
                            count += 1
                            seen.add((r, c))
                            stack = [(r, c)]
                            while stack:
                                cr, cc = stack.pop()
                                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                                    nr, nc = cr + dr, cc + dc
                                    if 0 <= nr < rows and 0 <= nc < columns and grid[nr][nc] == 1 \\
                                            and (nr, nc) not in seen:
                                        seen.add((nr, nc))
                                        stack.append((nr, nc))
                return count
        """,
        "brute": """
            def solve(grid):
                # union-find over land cells
                rows, columns = len(grid), len(grid[0])
                parent = {}
                def find(cell):
                    while parent[cell] != cell:
                        cell = parent[cell]
                    return cell
                for r in range(rows):
                    for c in range(columns):
                        if grid[r][c]:
                            parent[(r, c)] = (r, c)
                for r in range(rows):
                    for c in range(columns):
                        if grid[r][c]:
                            for nr, nc in ((r + 1, c), (r, c + 1)):
                                if nr < rows and nc < columns and grid[nr][nc]:
                                    parent[find((r, c))] = find((nr, nc))
                return len({find(cell) for cell in parent})
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 5), rng.randint(1, 5)
                return {'grid': [[1 if rng.random() < 0.45 else 0 for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-count-number-of-islands", "Count the Islands",
            "Can the candidate count connected components in a grid with a flood fill (DFS or BFS) or union-find, "
            "visiting each cell once.",
            ["**Starts a flood fill from each unvisited land cell** and counts how many fills it starts.",
             "**Marks cells visited** (a set, or overwriting the grid if allowed) so no cell is processed twice.",
             "**Uses only the four orthogonal neighbors** with bounds checks.",
             "**States O(rows x columns) time** and the space of the visited set or recursion; mentions "
             "iterative BFS/DFS to avoid deep recursion on a large island."],
            "counts land cells or edges; forgets to mark visited, looping forever or double counting; includes "
            "diagonals.",
            "a correct DFS or BFS flood fill with complexity stated.",
            "a clean flood fill with the recursion-depth concern handled, plus union-find as an alternative.",
            "Union-find over all land cells, joining orthogonal neighbors: near O(rows x columns).",
            "Scan the grid; on unvisited land, increment the count and flood-fill its island. O(rows x columns) "
            "time and space.",
            "All water (0); all land (1); diagonal-only touching cells (separate islands); a one-row grid.",
            "a correct flood fill, maybe recursive.",
            "the flood fill unaided with complexity and the visited handling.",
            "all of Mid, plus union-find and the streaming 'add land one cell at a time' variant.",
        ),
    },
    {
        "slug": "cb-rotting-fruit",
        "title": "Spoiling Fruit",
        "text": "In grid, 0 is an empty cell, 1 is fresh fruit and 2 is spoiled fruit. Every minute, each fresh fruit "
                "directly up, down, left or right of a spoiled fruit becomes spoiled. Return the number of minutes "
                "until no fresh fruit is left, 0 if there is none at the start, or -1 if some fresh fruit will "
                "never spoil.",
        "signature": "minutesToSpoil(grid: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 10", "grid[r][c] is 0, 1 or 2"],
        "examples": [
            {"input": {"grid": [[2, 1, 1], [1, 1, 0], [0, 1, 1]]},
             "explanation": "The spoiling spreads from the top-left corner and reaches the bottom-right fruit in "
                            "minute 4."},
            {"input": {"grid": [[2, 1, 1], [0, 1, 1], [1, 0, 1]]},
             "explanation": "The fruit in the bottom-left corner has no neighbor that can ever spoil it."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(grid):
                return draw_grid(grid)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                frontier = [(r, c) for r in range(rows) for c in range(columns) if grid[r][c] == 2]
                fresh = sum(row.count(1) for row in grid)
                state = [list(row) for row in grid]
                minutes = 0
                while frontier and fresh:
                    next_frontier = []
                    for r, c in frontier:
                        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < rows and 0 <= nc < columns and state[nr][nc] == 1:
                                state[nr][nc] = 2
                                fresh -= 1
                                next_frontier.append((nr, nc))
                    frontier = next_frontier
                    minutes += 1
                return minutes if fresh == 0 else -1
        """,
        "brute": """
            def solve(grid):
                state = [list(row) for row in grid]
                minutes = 0
                while True:
                    if not any(1 in row for row in state):
                        return minutes
                    rows, columns = len(state), len(state[0])
                    changed = []
                    for r in range(rows):
                        for c in range(columns):
                            if state[r][c] == 1:
                                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                                    if 0 <= nr < rows and 0 <= nc < columns and state[nr][nc] == 2:
                                        changed.append((r, c))
                                        break
                    if not changed:
                        return -1
                    for r, c in changed:
                        state[r][c] = 2
                    minutes += 1
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'grid': [[rng.choice((0, 1, 1, 2)) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-rotting-fruit", "Spoiling Fruit",
            "Can the candidate model a spreading process as a multi-source BFS, where BFS levels are minutes, and "
            "handle the never-finishes case.",
            ["**Seeds the queue with every spoiled fruit at once** (multi-source BFS), rather than one BFS per "
             "source.",
             "**Counts minutes by BFS level** and tracks the number of fresh fruit left.",
             "**Returns -1 when fresh fruit remains** after the queue empties, and 0 when none existed.",
             "**States O(rows x columns) time and space.**"],
            "runs a separate BFS from each spoiled fruit and takes a wrong combination; counts every processed "
            "cell as a minute; misses the -1 case.",
            "a correct multi-source BFS with level counting and both special cases.",
            "the multi-source BFS explained, with an off-by-one-free minute count and the fresh counter.",
            "Simulate minute by minute, scanning the whole grid each time: O((rows x columns)^2).",
            "Multi-source BFS from all spoiled fruit, one level per minute, tracking fresh fruit left. "
            "O(rows x columns) time and space.",
            "No fresh fruit (0); no spoiled fruit but some fresh (-1); unreachable fresh fruit behind empty cells "
            "(-1).",
            "the simulation or a BFS, correct.",
            "multi-source BFS unaided with both special cases.",
            "all of Mid, explaining why multi-source BFS is the same as adding a virtual source.",
        ),
    },
    {
        "slug": "cb-course-schedule",
        "title": "Finish Every Course",
        "text": "There are n courses labeled 0 to n - 1. Each pair [a, b] in prerequisites means course b must be "
                "completed before course a. Return true if it is possible to complete every course, and false "
                "otherwise.",
        "signature": "canFinish(n: integer, prerequisites: list of pairs of integers [a, b]) -> boolean",
        "constraints": ["1 <= n <= 2000", "0 <= prerequisites.length <= 5000", "0 <= a, b < n and a != b",
                        "No pair appears twice"],
        "examples": [
            {"input": {"n": 2, "prerequisites": [[1, 0]]}, "explanation": "Take course 0, then course 1."},
            {"input": {"n": 2, "prerequisites": [[1, 0], [0, 1]]},
             "explanation": "Each course must be completed before the other, so neither can start."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n, prerequisites):
                # depth-first search for a cycle: 0 = unvisited, 1 = on the current path, 2 = done
                needs = [[] for _ in range(n)]
                for a, b in prerequisites:
                    needs[a].append(b)
                state = [0] * n
                for start in range(n):
                    if state[start]:
                        continue
                    stack = [(start, 0)]
                    state[start] = 1
                    while stack:
                        node, index = stack[-1]
                        if index < len(needs[node]):
                            stack[-1] = (node, index + 1)
                            nxt = needs[node][index]
                            if state[nxt] == 1:
                                return False
                            if state[nxt] == 0:
                                state[nxt] = 1
                                stack.append((nxt, 0))
                        else:
                            state[node] = 2
                            stack.pop()
                return True
        """,
        "brute": """
            def solve(n, prerequisites):
                done = set()
                progress = True
                while progress:
                    progress = False
                    for course in range(n):
                        if course not in done and all(b in done for a, b in prerequisites if a == course):
                            done.add(course)
                            progress = True
                return len(done) == n
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 5)
                pairs = [[a, b] for a in range(n) for b in range(n) if a != b]
                return {'n': n, 'prerequisites': rng.sample(pairs, rng.randint(0, min(len(pairs), 6)))}
        """,
        "brief": make_brief(
            "cb-course-schedule", "Finish Every Course",
            "Can the candidate model prerequisites as a directed graph and recognize that the question is whether "
            "it has a cycle, answered with topological sort or DFS coloring.",
            ["**Builds the directed graph** with the right edge direction.",
             "**Detects a cycle** with Kahn's algorithm (in-degrees, count processed nodes) or DFS with three "
             "states.",
             "**Explains why a visited set alone isn't enough** for directed cycle detection.",
             "**States O(n + edges) time and space.**"],
            "uses undirected cycle detection; a single visited set that flags shared prerequisites as cycles; "
            "exponential path enumeration.",
            "Kahn's algorithm or DFS coloring, correct, with complexity.",
            "either method explained with the three-state reasoning, plus how to return an actual order.",
            "Repeatedly take any course whose prerequisites are all done until no progress: O(n x (n + edges)).",
            "Kahn's algorithm: start from courses with in-degree 0, remove edges, check all n get processed. "
            "O(n + edges).",
            "No prerequisites; a self-contained cycle among a subset; disconnected groups of courses; long "
            "chains.",
            "a correct cycle check with guidance on direction.",
            "Kahn's or DFS coloring unaided.",
            "all of Mid, returning a valid order, and discussing recursion depth for DFS on 2000 nodes.",
        ),
    },
    {
        "slug": "cb-maximum-subarray",
        "title": "Largest Subarray Sum",
        "text": "Given a list of integers nums, return the largest sum of any contiguous, non-empty subarray.",
        "signature": "maxSubarraySum(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4"],
        "examples": [
            {"input": {"nums": [-2, 1, -3, 4, -1, 2, 1, -5, 4]},
             "explanation": "The subarray [4, -1, 2, 1] adds up to 6."},
            {"input": {"nums": [-3, -1, -2]},
             "explanation": "Every value is negative, so the best is the single value -1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                best = current = nums[0]
                for value in nums[1:]:
                    current = max(value, current + value)
                    best = max(best, current)
                return best
        """,
        "brute": """
            def solve(nums):
                return max(sum(nums[i:j + 1]) for i in range(len(nums)) for j in range(i, len(nums)))
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-6, 6) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-maximum-subarray", "Largest Subarray Sum",
            "Can the candidate find Kadane's insight: the best subarray ending here either extends the previous "
            "one or starts fresh.",
            ["**Defines the best sum ending at each index** and the max(value, previous + value) choice.",
             "**Tracks the overall best separately.**",
             "**Handles all-negative input** (the answer is the largest single value, not 0).",
             "**States O(n) time and O(1) space**; may mention divide and conquer at O(n log n)."],
            "returns 0 for all-negative input; sums only positive values; O(n^3) without improvement.",
            "Kadane's algorithm, correct, with complexity.",
            "Kadane's derived as a DP, the all-negative case, and returning the subarray's bounds if asked.",
            "Sum every subarray: O(n^2) with running sums.",
            "Kadane: running best-ending-here and overall best. O(n) time, O(1) space.",
            "All negative; a single element; the best subarray being the whole list.",
            "Kadane's after the O(n^2) version, possibly with a hint.",
            "Kadane's unaided with the all-negative case.",
            "all of Mid, explaining it as DP, plus the circular variant.",
        ),
    },
    {
        "slug": "cb-jump-game",
        "title": "Reach the Last Position",
        "text": "You start at index 0 of a list nums. From index i you may jump forward any number of positions from "
                "0 up to nums[i]. Return true if you can reach the last index, and false otherwise.",
        "signature": "canReachEnd(nums: list of integers) -> boolean",
        "constraints": ["1 <= nums.length <= 10^4", "0 <= nums[i] <= 10^5"],
        "examples": [
            {"input": {"nums": [2, 3, 1, 1, 4]},
             "explanation": "Jump 1 to index 1, then 3 to the last index."},
            {"input": {"nums": [3, 2, 1, 0, 4]},
             "explanation": "Every route lands on index 3, whose 0 allows no further jump."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                farthest = 0
                for i, jump in enumerate(nums):
                    if i > farthest:
                        return False
                    farthest = max(farthest, i + jump)
                return True
        """,
        "brute": """
            def solve(nums):
                reachable = [False] * len(nums)
                reachable[0] = True
                for i in range(len(nums)):
                    if reachable[i]:
                        for step in range(1, nums[i] + 1):
                            if i + step < len(nums):
                                reachable[i + step] = True
                return reachable[-1]
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 3) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-jump-game", "Reach the Last Position",
            "Can the candidate replace a search over jump choices with a single greedy quantity: the farthest "
            "index reachable so far.",
            ["**Tracks the farthest reachable index** while scanning, failing when the scan passes it.",
             "**Explains why greedy is safe** (every index up to the farthest point is reachable).",
             "**States O(n) time and O(1) space**, contrasting with O(n^2) DP.",
             "**Handles a single element** (already at the end) and zeros."],
            "always takes the maximum jump (greedy on the wrong quantity); exponential recursion.",
            "a correct DP or the greedy, complexity stated.",
            "the O(n) greedy with its correctness argument, and the backwards 'last good index' variant.",
            "DP or BFS over indices marking reachable ones: O(n^2).",
            "Scan once keeping the farthest reachable index. O(n) time, O(1) space.",
            "One element (true); a 0 at index 0 with more elements (false); zeros that can be jumped over.",
            "a correct DP, or greedy with a hint.",
            "the greedy unaided with its argument.",
            "all of Mid, plus the minimum-jumps variant (BFS-like greedy levels).",
        ),
    },
    {
        "slug": "cb-task-scheduling",
        "title": "Tasks With a Cooldown",
        "text": "tasks lists jobs by their letter, and every job takes one time unit. Jobs can run in any order, and "
                "the processor may also sit idle for a unit. After a job with some letter runs, at least n time "
                "units must pass before another job with the same letter runs: if one runs at time t, the next can "
                "run at time t + n + 1 at the earliest. Return the fewest time units needed to run every job.",
        "signature": "leastTime(tasks: list of characters, n: integer) -> integer",
        "constraints": ["1 <= tasks.length <= 10^4", "tasks[i] is an uppercase English letter", "0 <= n <= 100"],
        "examples": [
            {"input": {"tasks": ["A", "A", "A", "B", "B", "B"], "n": 2},
             "explanation": "A, B, idle, A, B, idle, A, B takes 8 units."},
            {"input": {"tasks": ["A", "C", "A", "B", "D", "B"], "n": 1},
             "explanation": "A, B, A, B, C, D needs no idle time."},
        ],
        "compare": "exact",
        "solve": """
            def solve(tasks, n):
                counts = {}
                for task in tasks:
                    counts[task] = counts.get(task, 0) + 1
                highest = max(counts.values())
                tied = sum(1 for count in counts.values() if count == highest)
                return max(len(tasks), (highest - 1) * (n + 1) + tied)
        """,
        "brute": """
            def solve(tasks, n):
                # simulate: each unit run the available letter with the most jobs left
                remaining = {}
                for task in tasks:
                    remaining[task] = remaining.get(task, 0) + 1
                ready_at = {task: 0 for task in remaining}
                time = 0
                while any(remaining.values()):
                    available = [t for t in remaining if remaining[t] and ready_at[t] <= time]
                    if available:
                        pick = max(available, key=lambda t: (remaining[t], t))
                        remaining[pick] -= 1
                        ready_at[pick] = time + n + 1
                    time += 1
                return time
        """,
        "random_input": """
            def random_input(rng):
                return {'tasks': [rng.choice('ABC') for _ in range(rng.randint(1, 8))], 'n': rng.randint(0, 3)}
        """,
        "brief": make_brief(
            "cb-task-scheduling", "Tasks With a Cooldown",
            "Can the candidate reason about the most frequent job as the bottleneck, either with a counting "
            "formula or a greedy heap simulation, and justify it.",
            ["**Identifies the most frequent letter as the constraint**: its runs are separated by gaps of n.",
             "**Derives the formula** (max_count - 1) x (n + 1) + number of letters tied at max_count, and why "
             "the answer is at least len(tasks).",
             "**Or simulates greedily with a max-heap and a cooldown queue**, explaining why picking the most "
             "remaining job is right.",
             "**States complexity**: O(len(tasks)) for the formula; O(time x log 26) for the simulation."],
            "round-robins in input order; ignores that idle time can be filled by other jobs.",
            "a correct heap simulation or the formula with a partial justification.",
            "the formula derived from the 'frames' picture, the len(tasks) lower bound, and the simulation as a "
            "check.",
            "Simulate unit by unit, running the available letter with the most jobs left.",
            "Counting formula: max(len(tasks), (maxCount - 1) x (n + 1) + tiedCount). O(len(tasks)) time.",
            "n = 0 (just the job count); one letter only; many letters so no idling is needed; several letters "
            "tied for the most.",
            "a working simulation with guidance.",
            "the heap simulation or formula unaided, with reasoning.",
            "the formula with a crisp proof, and the variant that must keep the input order.",
        ),
    },
    {
        "slug": "cb-meeting-schedule-ii",
        "title": "Rooms Needed for Meetings",
        "text": "Given a list of meetings [start, end], return the smallest number of rooms needed so that every "
                "meeting has a room for its whole time. A meeting that ends at time t frees its room for a meeting "
                "that starts at time t.",
        "signature": "roomsNeeded(meetings: list of pairs of integers [start, end]) -> integer",
        "constraints": ["1 <= meetings.length <= 10^4", "0 <= start < end <= 10^6"],
        "examples": [
            {"input": {"meetings": [[0, 30], [5, 10], [15, 20]]},
             "explanation": "[0, 30] overlaps the other two, which don't overlap each other."},
            {"input": {"meetings": [[1, 5], [5, 10], [2, 6]]},
             "explanation": "[1, 5] and [2, 6] overlap, and [5, 10] can take the room [1, 5] frees at time 5."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(meetings):
                ends = []
                for start, end in sorted(meetings):
                    if ends and ends[0] <= start:
                        heapq.heapreplace(ends, end)
                    else:
                        heapq.heappush(ends, end)
                return len(ends)
        """,
        "brute": """
            def solve(meetings):
                points = {start for start, end in meetings}
                return max(sum(1 for start, end in meetings if start <= t < end) for t in points)
        """,
        "random_input": """
            def random_input(rng):
                meetings = []
                for _ in range(rng.randint(1, 6)):
                    start = rng.randint(0, 15)
                    meetings.append([start, start + rng.randint(1, 6)])
                return {'meetings': meetings}
        """,
        "brief": make_brief(
            "cb-meeting-schedule-ii", "Rooms Needed for Meetings",
            "Can the candidate see that the answer is the maximum number of meetings in progress at once, and "
            "compute it with a heap of end times or a sweep over sorted starts and ends.",
            ["**Sorts by start and keeps a min-heap of end times**, reusing a room when the earliest end is at or "
             "before the new start.",
             "**Or sweeps sorted start and end times** with two pointers, counting in-progress meetings.",
             "**Applies the boundary rule** (an end at t frees the room for a start at t).",
             "**States O(n log n) time and O(n) space.**"],
            "counts pairwise overlaps; checks only neighbors; gets the touching boundary wrong.",
            "the heap or sweep, correct, with complexity.",
            "either method with a clear reason it equals the peak concurrency, and the boundary traced.",
            "For each start time, count meetings in progress: O(n^2).",
            "Sort by start; min-heap of end times; reuse the room if heap top <= start. Heap size is the answer. "
            "O(n log n) time, O(n) space.",
            "Back-to-back meetings (one room); identical meetings; a single meeting; nested meetings.",
            "a heap or sweep after a hint.",
            "the heap or sweep unaided with the boundary right.",
            "both methods, plus assigning actual room numbers.",
        ),
    },
    {
        "slug": "cb-remove-node-from-end-of-linked-list",
        "title": "Remove the Nth Node From the End",
        "text": "Given the head of a singly linked list and an integer n, remove the n-th node counting from the end "
                "of the list (n = 1 is the last node), and return the head of the resulting list.",
        "signature": "removeFromEnd(head: head node of a singly linked list, n: integer) -> head node of the "
                     "resulting list",
        "constraints": ["The examples write a linked list as its values from head to tail",
                        "The list has between 1 and 30 nodes", "0 <= node value <= 100",
                        "1 <= n <= the number of nodes"],
        "examples": [
            {"input": {"head": [1, 2, 3, 4, 5], "n": 2},
             "explanation": "The second node from the end holds 4, so it is removed."},
            {"input": {"head": [1], "n": 1}, "explanation": "Removing the only node leaves an empty list."},
        ],
        "compare": "exact",
        "solve": """
            def solve(head, n):
                # nodes as [value, next]; two pointers n apart from a dummy node
                dummy = [None, None]
                tail = dummy
                for value in head:
                    tail[1] = [value, None]
                    tail = tail[1]
                lead = trail = dummy
                for _ in range(n):
                    lead = lead[1]
                while lead[1] is not None:
                    lead = lead[1]
                    trail = trail[1]
                trail[1] = trail[1][1]
                values = []
                node = dummy[1]
                while node is not None:
                    values.append(node[0])
                    node = node[1]
                return values
        """,
        "brute": """
            def solve(head, n):
                position = len(head) - n
                return head[:position] + head[position + 1:]
        """,
        "random_input": """
            def random_input(rng):
                head = [rng.randint(0, 9) for _ in range(rng.randint(1, 8))]
                return {'head': head, 'n': rng.randint(1, len(head))}
        """,
        "brief": make_brief(
            "cb-remove-node-from-end-of-linked-list", "Remove the Nth Node From the End",
            "Can the candidate locate a node relative to the end in one pass using two pointers a fixed distance "
            "apart, and handle removing the head with a dummy node.",
            ["**Uses two pointers n apart** so the trailing one stops just before the node to remove.",
             "**Uses a dummy head** so removing the first node needs no special case.",
             "**Contrasts with two passes** (count the length, then walk) and states both are O(L).",
             "**States O(L) time and O(1) space.**"],
            "copies values into an array and rebuilds; off by one on which node is removed; crashes when n equals "
            "the length.",
            "a correct two-pass or one-pass solution with complexity.",
            "the one-pass two-pointer solution with a dummy head, traced on removing the head.",
            "Count the length, then walk to the node before position L - n and unlink: two passes, O(L).",
            "Advance a lead pointer n steps from a dummy, then move both until the lead reaches the end; unlink "
            "the trailing pointer's next. One pass, O(1) space.",
            "Removing the head (n = length); removing the last node (n = 1); a one-node list.",
            "a correct two-pass solution.",
            "the one-pass two-pointer solution unaided.",
            "all of Mid quickly, with the dummy-node reasoning.",
        ),
    },
]
