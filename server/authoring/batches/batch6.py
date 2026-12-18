"""Batch 6: the remaining eleven Hard problems. See write_batch.py for the shape."""
import textwrap

from authoring.batches.briefs import make_brief


def joined(*parts):
    """Code pieces written at different indents, as one dedented source."""
    return "\n\n".join(textwrap.dedent(part).strip() for part in parts)


GRID_DIAGRAM = """
    def diagram(**arguments):
        grid = arguments.get('grid') or arguments.get('matrix') or arguments.get('board')
        return draw_grid(grid)
"""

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

PROBLEMS = [
    {
        "slug": "cb-longest-increasing-path-in-matrix",
        "title": "Longest Climbing Path in a Grid",
        "text": "Given a grid of integers, return the number of cells on the longest path where each step moves up, "
                "down, left or right (not diagonally, and not off the grid) to a strictly larger value.",
        "signature": "longestClimb(matrix: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 200", "0 <= matrix[r][c] <= 2^31 - 1"],
        "examples": [
            {"input": {"matrix": [[9, 9, 4], [6, 6, 8], [2, 1, 1]]},
             "explanation": "The path through 1, 2, 6 and 9 climbs at every step, starting from the bottom row."},
            {"input": {"matrix": [[3, 4, 5], [3, 2, 6], [2, 2, 1]]},
             "explanation": "3, 4 and 5 along the top row, then down to 6."},
        ],
        "compare": "exact",
        "diagram": GRID_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(matrix):
                rows, columns = len(matrix), len(matrix[0])
                cells = sorted((matrix[r][c], r, c) for r in range(rows) for c in range(columns))
                longest = [[1] * columns for _ in range(rows)]
                # from the largest value down: a cell's best path is 1 + its best larger neighbor's
                for value, r, c in reversed(cells):
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < rows and 0 <= nc < columns and matrix[nr][nc] > value:
                            longest[r][c] = max(longest[r][c], longest[nr][nc] + 1)
                return max(max(row) for row in longest)
        """,
        "brute": """
            def solve(matrix):
                rows, columns = len(matrix), len(matrix[0])
                def walk(r, c):
                    best = 1
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < rows and 0 <= nc < columns and matrix[nr][nc] > matrix[r][c]:
                            best = max(best, 1 + walk(nr, nc))
                    return best
                return max(walk(r, c) for r in range(rows) for c in range(columns))
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 3), rng.randint(1, 3)
                return {'matrix': [[rng.randint(0, 6) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-longest-increasing-path-in-matrix", "Longest Climbing Path in a Grid",
            "Can the candidate see that strictly increasing moves form a DAG, so a DFS with memoization (or a "
            "topological order) computes every cell's best path once.",
            ["**Memoizes the best path starting at each cell**, explaining why no visited set is needed (values "
             "strictly increase, so no cycles).",
             "**Or processes cells in sorted order / topological order** by in-degree.",
             "**States O(rows x columns) time** (each cell and edge once) and O(rows x columns) space.",
             "**Mentions recursion depth** for large grids and an iterative alternative."],
            "plain DFS from every cell with no memoization (exponential); a visited set that blocks valid paths.",
            "memoized DFS, correct, with complexity.",
            "memoized DFS with the DAG argument, plus the topological alternative and the recursion-depth "
            "concern.",
            "DFS from every cell exploring all increasing paths without memoization: exponential.",
            "Memoized DFS (or sorting cells and relaxing from largest to smallest). O(rows x columns).",
            "All equal values (1); a single cell; a strictly increasing snake through the whole grid.",
            "(rarely asked) a correct memoized DFS with help.",
            "memoized DFS with a hint, complexity stated.",
            "memoized DFS unaided with the DAG reasoning and an iterative version discussed.",
        ),
    },
    {
        "slug": "cb-swim-in-rising-water",
        "title": "Crossing a Flooding Grid",
        "text": "grid is an n by n grid holding each number from 0 to n^2 - 1 exactly once, as the height of each "
                "cell. At time t the water everywhere is t deep, and you can move instantly between two cells "
                "directly up, down, left or right of each other when both heights are at most t. Starting in the "
                "top-left cell, return the smallest time t at which you can reach the bottom-right cell.",
        "signature": "earliestCrossing(grid: list of lists of integers) -> integer",
        "constraints": ["1 <= n <= 50", "grid holds each integer from 0 to n^2 - 1 exactly once"],
        "examples": [
            {"input": {"grid": [[0, 2], [1, 3]]},
             "explanation": "The bottom-right cell has height 3, so nothing earlier than time 3 can work, and at "
                            "time 3 every cell is covered."},
            {"input": {"grid": [[0, 1, 7], [8, 2, 9], [5, 3, 4]]},
             "explanation": "At time 4 the route 0, 1, 2, 3, 4 is all covered; the cells 7, 8 and 9 are never "
                            "needed."},
        ],
        "compare": "exact",
        "diagram": GRID_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": """
            import heapq

            def solve(grid):
                n = len(grid)
                heap = [(grid[0][0], 0, 0)]
                seen = {(0, 0)}
                while heap:
                    time, r, c = heapq.heappop(heap)
                    if (r, c) == (n - 1, n - 1):
                        return time
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                            seen.add((nr, nc))
                            heapq.heappush(heap, (max(time, grid[nr][nc]), nr, nc))
        """,
        "brute": """
            def solve(grid):
                n = len(grid)
                t = 0
                while True:
                    if grid[0][0] <= t:
                        reached = {(0, 0)}
                        stack = [(0, 0)]
                        while stack:
                            r, c = stack.pop()
                            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in reached and grid[nr][nc] <= t:
                                    reached.add((nr, nc))
                                    stack.append((nr, nc))
                        if (n - 1, n - 1) in reached:
                            return t
                    t += 1
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 4)
                values = list(range(n * n))
                rng.shuffle(values)
                return {'grid': [values[r * n:(r + 1) * n] for r in range(n)]}
        """,
        "brief": make_brief(
            "cb-swim-in-rising-water", "Crossing a Flooding Grid",
            "Can the candidate recognize a minimax path problem (minimize the largest height on the route) and "
            "solve it with a modified Dijkstra, binary search plus BFS, or union-find in increasing order.",
            ["**Restates the goal** as the path minimizing its maximum height, including both corners.",
             "**Uses Dijkstra with max instead of sum**, or binary search on t with a reachability check, or "
             "union-find adding cells in height order.",
             "**States complexity**: O(n^2 log n) for the heap version.",
             "**Explains why plain BFS by steps doesn't answer it.**"],
            "shortest path by number of steps; greedy step to the lowest neighbor; ignores the start cell's "
            "height.",
            "a correct binary search plus BFS, or heap-based solution, with complexity.",
            "the minimax Dijkstra with a correctness argument, and one alternative compared.",
            "Try t = 0, 1, 2, ... and test reachability with BFS each time: O(n^4).",
            "Dijkstra where a path's cost is the max height on it. O(n^2 log n) time, O(n^2) space.",
            "n = 1 (0); the target being the highest cell; a route that must go around high cells.",
            "(rarely asked) a correct reachability check with guidance.",
            "binary search plus BFS with hints.",
            "the minimax Dijkstra or union-find unaided, with alternatives compared.",
        ),
    },
    {
        "slug": "cb-n-queens-ii",
        "title": "Count Peaceful Queen Placements",
        "text": "Return the number of ways to place n queens on an n by n chessboard so that no two queens share a "
                "row, a column or a diagonal. In the picture, Q is a queen and . is an empty square.",
        "signature": "countPlacements(n: integer) -> integer",
        "constraints": ["1 <= n <= 9"],
        "examples": [
            {"input": {"n": 4}, "explanation": "There are two placements; one is pictured, and the other is its "
                                               "mirror image."},
            {"input": {"n": 1}, "explanation": "A single queen on a 1 by 1 board is the only placement."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(n):
                # the first placement found, row by row
                def place(row, columns):
                    if row == n:
                        return columns
                    for c in range(n):
                        if all(c != pc and abs(c - pc) != row - pr for pr, pc in enumerate(columns)):
                            found = place(row + 1, columns + [c])
                            if found:
                                return found
                    return None
                columns = place(0, [])
                return '\\n'.join(' '.join('Q' if c == columns[r] else '.' for c in range(n)) for r in range(n))
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(n):
                count = 0
                columns, diagonals, anti = set(), set(), set()
                def place(row):
                    nonlocal count
                    if row == n:
                        count += 1
                        return
                    for c in range(n):
                        if c in columns or row - c in diagonals or row + c in anti:
                            continue
                        columns.add(c)
                        diagonals.add(row - c)
                        anti.add(row + c)
                        place(row + 1)
                        columns.discard(c)
                        diagonals.discard(row - c)
                        anti.discard(row + c)
                place(0)
                return count
        """,
        "brute": """
            from itertools import permutations

            def solve(n):
                count = 0
                for columns in permutations(range(n)):
                    if len({r - c for r, c in enumerate(columns)}) == n and len({r + c for r, c in enumerate(columns)}) == n:
                        count += 1
                return count
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(1, 7)}
        """,
        "brief": make_brief(
            "cb-n-queens-ii", "Count Peaceful Queen Placements",
            "Can the candidate write a backtracking search with constant-time conflict checks, placing one queen "
            "per row.",
            ["**Places one queen per row**, which removes row conflicts by construction.",
             "**Tracks used columns and both diagonals** (row - column and row + column) in sets or arrays for "
             "O(1) checks.",
             "**Backtracks cleanly**, undoing each placement.",
             "**Discusses complexity** (roughly O(n!)) and optimizations (bitmasks, symmetry)."],
            "tries every arrangement of n queens on n^2 squares; checks conflicts by scanning the whole board; "
            "misses one diagonal direction.",
            "correct row-by-row backtracking with set-based checks.",
            "backtracking with O(1) checks, a clear complexity discussion, and bitmask or symmetry ideas.",
            "Try every permutation of columns and check the diagonals: O(n! x n).",
            "Row-by-row backtracking with column and diagonal sets. Roughly O(n!) time, O(n) space.",
            "n = 1 (1); n = 2 and 3 (0); larger n where pruning matters.",
            "(rarely asked) correct backtracking with help on diagonals.",
            "backtracking with diagonal sets after hints.",
            "the backtracking unaided with O(1) checks and optimizations discussed.",
        ),
    },
    {
        "slug": "cb-split-array-largest-sum",
        "title": "Split Into Parts With the Smallest Largest Sum",
        "text": "Split the list nums into exactly k non-empty contiguous parts. Among all ways to split it, return "
                "the smallest possible value of the largest part's sum.",
        "signature": "smallestLargestSum(nums: list of integers, k: integer) -> integer",
        "constraints": ["1 <= nums.length <= 1000", "0 <= nums[i] <= 10^6", "1 <= k <= min(50, nums.length)"],
        "examples": [
            {"input": {"nums": [7, 2, 5, 10, 8], "k": 2},
             "explanation": "[7, 2, 5] and [10, 8] have sums 14 and 18, and no split does better than 18."},
            {"input": {"nums": [1, 2, 3, 4, 5], "k": 2},
             "explanation": "[1, 2, 3] and [4, 5] have sums 6 and 9."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, k):
                def parts_needed(limit):
                    parts, running = 1, 0
                    for value in nums:
                        if running + value > limit:
                            parts += 1
                            running = 0
                        running += value
                    return parts
                low, high = max(nums), sum(nums)
                while low < high:
                    middle = (low + high) // 2
                    if parts_needed(middle) <= k:
                        high = middle
                    else:
                        low = middle + 1
                return low
        """,
        "brute": """
            from itertools import combinations

            def solve(nums, k):
                best = None
                for cuts in combinations(range(1, len(nums)), k - 1):
                    bounds = [0, *cuts, len(nums)]
                    largest = max(sum(nums[a:b]) for a, b in zip(bounds, bounds[1:]))
                    if best is None or largest < best:
                        best = largest
                return best
        """,
        "random_input": """
            def random_input(rng):
                nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 7))]
                return {'nums': nums, 'k': rng.randint(1, len(nums))}
        """,
        "brief": make_brief(
            "cb-split-array-largest-sum", "Split Into Parts With the Smallest Largest Sum",
            "Can the candidate binary search on the answer with a greedy feasibility check, or set up the "
            "interval DP, and explain why greedy packing is optimal for a fixed limit.",
            ["**Defines feasibility for a limit**: greedily fill parts until the next value would exceed it, and "
             "count the parts.",
             "**Argues monotonicity** (a larger limit never needs more parts) and searches between max(nums) and "
             "sum(nums).",
             "**States O(n log(sum)) time**, versus O(k x n^2) for the DP.",
             "**Handles zeros and k = n.**"],
            "greedy splitting by averages; trying all splits without bound; wrong search bounds.",
            "a correct DP or binary search with complexity.",
            "binary search on the answer with the greedy-check proof, and the DP as a comparison.",
            "Try every placement of k - 1 cuts: O(C(n, k - 1) x n).",
            "Binary search the limit in [max, sum] with a greedy part count. O(n log(sum)) time, O(1) space.",
            "k = 1 (the total); k = n (the maximum); zeros in nums; one very large value.",
            "(rarely asked) a DP or search with heavy guidance.",
            "binary search on the answer after a hint.",
            "binary search unaided with the greedy-feasibility argument, and the DP compared.",
        ),
    },
    {
        "slug": "cb-word-ladder",
        "title": "Shortest Word Ladder",
        "text": "A ladder from begin to end is a sequence of words that starts with begin, ends with end, and where "
                "each word after the first is in words and differs from the word before it in exactly one letter "
                "position. Return the number of words in the shortest ladder, counting both begin and end, or 0 if "
                "no ladder exists. begin itself does not need to be in words.",
        "signature": "ladderLength(begin: string, end: string, words: list of strings) -> integer",
        "constraints": ["1 <= begin.length <= 10", "end and every word have the same length as begin",
                        "1 <= words.length <= 5000", "All words are lowercase, all different, and begin != end"],
        "examples": [
            {"input": {"begin": "cold", "end": "warm",
                       "words": ["cord", "card", "ward", "warm", "worm", "word", "wore"]},
             "explanation": "One shortest ladder is cold, cord, card, ward, warm."},
            {"input": {"begin": "abc", "end": "xyz", "words": ["abd", "xyz"]},
             "explanation": "No chain of one-letter changes through the list connects abc to xyz."},
        ],
        "compare": "exact",
        "solve": """
            from collections import deque

            def solve(begin, end, words):
                remaining = set(words)
                if end not in remaining:
                    return 0
                queue = deque([(begin, 1)])
                remaining.discard(begin)
                while queue:
                    word, length = queue.popleft()
                    if word == end:
                        return length
                    for i in range(len(word)):
                        for letter in 'abcdefghijklmnopqrstuvwxyz':
                            candidate = word[:i] + letter + word[i + 1:]
                            if candidate in remaining:
                                remaining.discard(candidate)
                                queue.append((candidate, length + 1))
                return 0
        """,
        "brute": """
            def solve(begin, end, words):
                def one_apart(a, b):
                    return sum(x != y for x, y in zip(a, b)) == 1
                # relax distances until nothing changes
                distance = {begin: 1}
                changed = True
                while changed:
                    changed = False
                    for word in words:
                        for known, d in list(distance.items()):
                            if one_apart(known, word) and distance.get(word, 10 ** 9) > d + 1:
                                distance[word] = d + 1
                                changed = True
                return distance.get(end, 0) if end in words else 0
        """,
        "random_input": """
            def random_input(rng):
                length = rng.randint(1, 3)
                pool = list({''.join(rng.choice('ab') for _ in range(length)) for _ in range(8)})
                begin = ''.join(rng.choice('ab') for _ in range(length))
                end = rng.choice(pool)
                if end == begin:
                    end = ''.join('b' if ch == 'a' else 'a' for ch in begin)
                words = rng.sample(pool, rng.randint(1, len(pool)))
                if rng.random() < 0.7 and end not in words:
                    words.append(end)
                return {'begin': begin, 'end': end, 'words': words}
        """,
        "brief": make_brief(
            "cb-word-ladder", "Shortest Word Ladder",
            "Can the candidate model words as graph nodes connected by one-letter changes and find the shortest "
            "path with BFS, generating neighbors efficiently.",
            ["**Uses BFS** (unweighted shortest path) and explains why DFS is wrong here.",
             "**Generates neighbors by changing one letter at a time** (26 x L per word), or with wildcard "
             "patterns like h*t, instead of comparing all pairs.",
             "**Marks words visited when enqueued** to avoid re-processing.",
             "**States O(N x L x 26) time** and can mention bidirectional BFS."],
            "DFS for shortest path; compares every pair of words on every step; forgets to check end is in the "
            "list.",
            "a correct BFS with one-letter neighbor generation and complexity.",
            "BFS with wildcard buckets or bidirectional search, with the cost trade-offs explained.",
            "Build the full graph by comparing all pairs of words: O(N^2 x L), then BFS.",
            "BFS from begin, generating neighbors by changing each letter and checking a set. O(N x L x 26 x L).",
            "end not in the list (0); begin one letter from end (2); begin itself appearing in the list.",
            "(rarely asked) a BFS with help building the graph.",
            "BFS with efficient neighbor generation after a hint.",
            "BFS unaided, plus bidirectional BFS or wildcard buckets.",
        ),
    },
    {
        "slug": "cb-merge-k-sorted-linked-lists",
        "title": "Merge k Sorted Linked Lists",
        "text": "Given a list of k singly linked lists, each sorted in non-decreasing order, merge them all into one "
                "sorted linked list and return its head.",
        "signature": "mergeKLists(lists: list of head nodes of sorted linked lists) -> head node of the merged list",
        "constraints": ["The examples write each linked list as its values from head to tail",
                        "0 <= k <= 10^4", "Each list has between 0 and 500 nodes, and all lists together at most "
                                         "10^4", "-10^4 <= node value <= 10^4"],
        "examples": [
            {"input": {"lists": [[1, 4, 5], [1, 3, 4], [2, 6]]},
             "explanation": "Taking the smallest front value across the three lists each time gives the result."},
            {"input": {"lists": []}, "explanation": "There are no lists, so the merged list is empty."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(lists):
                heap = [(values[0], i, 0) for i, values in enumerate(lists) if values]
                heapq.heapify(heap)
                merged = []
                while heap:
                    value, i, j = heapq.heappop(heap)
                    merged.append(value)
                    if j + 1 < len(lists[i]):
                        heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
                return merged
        """,
        "brute": """
            def solve(lists):
                return sorted(value for values in lists for value in values)
        """,
        "random_input": """
            def random_input(rng):
                return {'lists': [sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 4)))
                                  for _ in range(rng.randint(0, 4))]}
        """,
        "brief": make_brief(
            "cb-merge-k-sorted-linked-lists", "Merge k Sorted Linked Lists",
            "Can the candidate generalize the two-list merge to k lists efficiently, with a min-heap of the "
            "current heads or pairwise divide-and-conquer merging.",
            ["**Keeps a min-heap of the k current heads**, popping the smallest and pushing its successor.",
             "**Or merges lists in pairs** (like merge sort) and explains why that's O(N log k) while merging "
             "one by one is O(N x k).",
             "**Breaks heap ties** safely (an index in the tuple) in languages that can't compare nodes.",
             "**Handles empty lists and k = 0.**"],
            "concatenates and sorts without discussion; merges sequentially and calls it optimal; crashes on "
            "empty lists.",
            "a heap or pairwise merge with O(N log k) stated.",
            "both approaches compared, with tie-breaking and the space trade-off explained.",
            "Collect all values and sort: O(N log N). Or merge lists one at a time: O(N x k).",
            "Min-heap of current heads: O(N log k) time, O(k) space. Pairwise merging is also O(N log k).",
            "k = 0; all lists empty; one list; duplicate values across lists.",
            "(rarely asked) a sequential merge with understanding of its cost.",
            "the heap solution with a hint.",
            "heap or divide-and-conquer unaided, with both compared.",
        ),
    },
    {
        "slug": "cb-minimum-window-with-characters",
        "title": "Smallest Window Containing All Letters",
        "text": "Given strings s and t, return the shortest substring of s that contains every character of t, "
                "including repeats (each character at least as many times as it appears in t). If several are "
                "equally short, return the one that starts first. Return an empty string if there is none. "
                "Uppercase and lowercase letters are different characters.",
        "signature": "smallestWindow(s: string, t: string) -> string",
        "constraints": ["1 <= s.length, t.length <= 10^5", "s and t contain only English letters"],
        "examples": [
            {"input": {"s": "xaybxcxba", "t": "abc"},
             "explanation": "cxba at the end contains a, b and c, and every other substring that does is longer."},
            {"input": {"s": "aa", "t": "aaa"}, "explanation": "s has two a's, but t needs three."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s, t):
                need = {}
                for character in t:
                    need[character] = need.get(character, 0) + 1
                missing = len(t)
                best_start, best_length = 0, None
                left = 0
                for right, character in enumerate(s):
                    if need.get(character, 0) > 0:
                        missing -= 1
                    need[character] = need.get(character, 0) - 1
                    while missing == 0:
                        if best_length is None or right - left + 1 < best_length:
                            best_start, best_length = left, right - left + 1
                        need[s[left]] += 1
                        if need[s[left]] > 0:
                            missing += 1
                        left += 1
                return '' if best_length is None else s[best_start:best_start + best_length]
        """,
        "brute": """
            def solve(s, t):
                def covers(window):
                    return all(window.count(ch) >= t.count(ch) for ch in set(t))
                for length in range(len(t), len(s) + 1):
                    for start in range(len(s) - length + 1):
                        if covers(s[start:start + length]):
                            return s[start:start + length]
                return ''
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('abcA') for _ in range(rng.randint(1, 10))),
                        't': ''.join(rng.choice('abA') for _ in range(rng.randint(1, 3)))}
        """,
        "brief": make_brief(
            "cb-minimum-window-with-characters", "Smallest Window Containing All Letters",
            "Can the candidate run a variable-size sliding window: expand until the window covers t, then shrink "
            "from the left while it still does, tracking coverage in O(1).",
            ["**Counts what t needs** and tracks how many required characters are still missing.",
             "**Expands right until covered, then shrinks left** while staying covered, recording the best "
             "window.",
             "**Handles repeated characters in t** (counts, not a set) and the tie rule.",
             "**States O(|s| + |t|) time** and O(alphabet) space."],
            "checks every substring; treats t as a set and ignores repeats; recomputes coverage from scratch for "
            "each window.",
            "a correct sliding window with counts, complexity stated.",
            "the window with an O(1) 'missing' counter, the tie rule handled, and edge cases traced.",
            "Check every substring for coverage, shortest first: O(|s|^2 x alphabet).",
            "Sliding window with a need-count map and a missing counter. O(|s| + |t|) time.",
            "t longer than s; no valid window; t with repeated characters; case differences; several equally "
            "short windows.",
            "(rarely asked) a correct but slow solution with understanding.",
            "the sliding window with guidance on shrinking.",
            "the sliding window unaided with the O(1) coverage counter.",
        ),
    },
    {
        "slug": "cb-sliding-window-maximum",
        "title": "Maximum of Every Window",
        "text": "Given a list nums and an integer k, return the maximum of every window of k consecutive values, from "
                "the leftmost window to the rightmost.",
        "signature": "windowMaximums(nums: list of integers, k: integer) -> list of integers",
        "constraints": ["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4", "1 <= k <= nums.length"],
        "examples": [
            {"input": {"nums": [4, 2, 12, 3, 8, 1, 7], "k": 3},
             "explanation": "The first three windows all contain 12, and the last two, 3 8 1 and 8 1 7, have "
                            "maximum 8."},
            {"input": {"nums": [9, 1], "k": 1}, "explanation": "Each window holds a single value."},
        ],
        "compare": "exact",
        "solve": """
            from collections import deque

            def solve(nums, k):
                window = deque()
                maximums = []
                for i, value in enumerate(nums):
                    while window and nums[window[-1]] <= value:
                        window.pop()
                    window.append(i)
                    if window[0] <= i - k:
                        window.popleft()
                    if i >= k - 1:
                        maximums.append(nums[window[0]])
                return maximums
        """,
        "brute": """
            def solve(nums, k):
                return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]
        """,
        "random_input": """
            def random_input(rng):
                nums = [rng.randint(-5, 5) for _ in range(rng.randint(1, 9))]
                return {'nums': nums, 'k': rng.randint(1, len(nums))}
        """,
        "brief": make_brief(
            "cb-sliding-window-maximum", "Maximum of Every Window",
            "Can the candidate use a monotonic deque of indices so each window's maximum is at the front, giving "
            "O(n) overall.",
            ["**Keeps a deque of indices with decreasing values**, dropping smaller values from the back when a "
             "new value arrives (they can never be a maximum again).",
             "**Drops the front index when it leaves the window.**",
             "**Explains the amortized O(n)** (each index enters and leaves once).",
             "**Can compare with a heap** (O(n log n), lazy deletion)."],
            "recomputes each window's maximum (O(n x k)) and stops; a deque of values that can't tell when the "
            "front leaves the window.",
            "a heap with lazy deletion or the deque, complexity stated.",
            "the monotonic deque with the amortized argument and both eviction rules explained.",
            "Take the max of each window directly: O(n x k).",
            "Monotonic decreasing deque of indices. O(n) time, O(k) space.",
            "k = 1 (the list itself); k = n (one value); equal values; strictly increasing or decreasing input.",
            "(rarely asked) the heap approach with help.",
            "a heap or deque solution after hints.",
            "the deque unaided with the amortized argument.",
        ),
    },
    {
        "slug": "cb-largest-rectangle-in-histogram",
        "title": "Largest Rectangle Under the Bars",
        "text": "heights[i] is the height of a bar of width 1, and the bars stand side by side. Return the area of "
                "the largest rectangle that fits inside the bars: it covers a run of whole bars, and its height is "
                "at most the shortest bar in that run. In the pictures, ## is part of a bar and [] marks the cells "
                "of the largest rectangle.",
        "signature": "largestRectangle(heights: list of integers) -> integer",
        "constraints": ["1 <= heights.length <= 10^5", "0 <= heights[i] <= 10^4"],
        "examples": [
            {"input": {"heights": [2, 4, 5, 1, 3, 3]},
             "explanation": "The bars of heights 4 and 5 hold a rectangle 2 wide and 4 tall, an area of 8."},
            {"input": {"heights": [2, 2, 2, 1]},
             "explanation": "The three bars of height 2 hold a rectangle 3 wide and 2 tall, an area of 6."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(heights):
                n = len(heights)
                best = (-1, 0, 0, 0)
                for i in range(n):
                    low = heights[i]
                    for j in range(i, n):
                        low = min(low, heights[j])
                        area = (j - i + 1) * low
                        if area > best[0]:
                            best = (area, i, j, low)
                _, left, right, level = best
                rows = []
                for row in range(max(heights), 0, -1):
                    line = ''
                    for k in range(n):
                        if left <= k <= right and row <= level:
                            line += '[]'
                        elif heights[k] >= row:
                            line += '##'
                        else:
                            line += '  '
                    rows.append(line.rstrip())
                rows.append('--' * n)
                return '\\n'.join(rows)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(heights):
                stack = []
                best = 0
                for i, height in enumerate(heights + [0]):
                    start = i
                    while stack and stack[-1][1] >= height:
                        index, bar = stack.pop()
                        best = max(best, bar * (i - index))
                        start = index
                    stack.append((start, height))
                return best
        """,
        "brute": """
            def solve(heights):
                best = 0
                for i in range(len(heights)):
                    low = heights[i]
                    for j in range(i, len(heights)):
                        low = min(low, heights[j])
                        best = max(best, low * (j - i + 1))
                return best
        """,
        "random_input": """
            def random_input(rng):
                return {'heights': [rng.randint(0, 6) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-largest-rectangle-in-histogram", "Largest Rectangle Under the Bars",
            "Can the candidate find, for each bar, how far a rectangle of its height extends left and right, "
            "using a monotonic stack to get all of those boundaries in one pass.",
            ["**Frames each candidate rectangle by its shortest bar**, extending to the nearest shorter bar on "
             "each side.",
             "**Uses an increasing stack of (start index, height)**, computing areas as bars are popped.",
             "**Flushes the stack at the end** (a sentinel 0 or a final loop).",
             "**States O(n) time and O(n) space**, and the amortized argument."],
            "only checks single bars or adjacent pairs; uses the tallest bar; O(n^3) with no improvement.",
            "the O(n^2) expand-from-each-bar approach well explained, or a monotonic stack with minor bugs.",
            "the monotonic stack solution, the sentinel, and a correct trace of an example.",
            "For each starting bar, extend right tracking the minimum height: O(n^2).",
            "One pass with an increasing stack; pop and compute an area whenever a shorter bar arrives. O(n) "
            "time, O(n) space.",
            "All bars equal; strictly increasing or decreasing heights; zero-height bars; a single bar.",
            "(rarely asked) the O(n^2) approach with understanding.",
            "the O(n^2) approach, reaching the stack with substantial hints.",
            "the monotonic stack unaided with the amortized argument.",
        ),
    },
    {
        "slug": "cb-binary-tree-maximum-path-sum",
        "title": "Largest Path Sum in a Tree",
        "text": "A path in a binary tree is a sequence of at least one node where each pair of neighboring nodes is "
                "connected by an edge, and no node appears twice. The path does not have to pass through the root. "
                "Given the root of a binary tree, return the largest sum of node values on any path.",
        "signature": "maxPathSum(root: root node of a binary tree) -> integer",
        "constraints": ["The examples write the tree in level order, with null for a missing child",
                        "The tree has between 1 and 3 * 10^4 nodes", "-1000 <= node value <= 1000"],
        "examples": [
            {"input": {"root": [1, 2, 3]}, "explanation": "The path 2, 1, 3 adds up to 6."},
            {"input": {"root": [-3, 4, 5, None, None, -1, 6]},
             "explanation": "The path 4, -3, 5, 6 adds up to 12; passing through -3 is still worth it."},
        ],
        "compare": "exact",
        "diagram": TREE_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": joined(BUILD_TREE, """
            def solve(root):
                tree = build(root)
                best = tree[0]
                gain = {}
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
                    left = max(gain[id(node[1])], 0) if node[1] is not None else 0
                    right = max(gain[id(node[2])], 0) if node[2] is not None else 0
                    best = max(best, node[0] + left + right)
                    gain[id(node)] = node[0] + max(left, right)
                return best
        """),
        "brute": """
            def solve(root):
                # nodes by level-order position, an undirected adjacency, then every path between two nodes
                present = [0]
                neighbors = {0: []}
                slot, k = 1, 0
                while k < len(present) and slot < len(root):
                    for _ in range(2):
                        if slot < len(root) and root[slot] is not None:
                            neighbors[slot] = [present[k]]
                            neighbors[present[k]].append(slot)
                            present.append(slot)
                        slot += 1
                    k += 1
                best = None
                for start in present:
                    totals = {start: root[start]}
                    queue = [start]
                    for node in queue:
                        for nxt in neighbors[node]:
                            if nxt not in totals:
                                totals[nxt] = totals[node] + root[nxt]
                                queue.append(nxt)
                    top = max(totals.values())
                    best = top if best is None else max(best, top)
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
                    tree = grow(rng.randint(1, 5))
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
            "cb-binary-tree-maximum-path-sum", "Largest Path Sum in a Tree",
            "Can the candidate separate what a node returns to its parent (the best downward path through it) "
            "from the best path that bends at it, and drop negative branches.",
            ["**Returns the best one-sided gain** (node value plus the better child's gain, ignoring negative "
             "gains).",
             "**Updates a global best with the path that bends at the node** (value + left gain + right gain).",
             "**Handles all-negative trees** (the answer is the largest single value, not 0).",
             "**States O(n) time and O(h) space.**"],
            "returns left + right + value to the parent (not a valid path); initializes the best to 0; only "
            "considers root-to-leaf paths.",
            "a correct post-order solution with the two quantities, complexity stated.",
            "the solution with a clear explanation of returned versus recorded values, negatives clamped, and "
            "all-negative trees traced.",
            "For every pair of nodes, sum the path between them: O(n^2) or worse.",
            "Post-order DFS returning max(0, best downward gain) and updating the best bend. O(n) time, O(h) "
            "space.",
            "A single node; all negative values; the best path entirely inside a subtree; a long chain.",
            "(rarely asked) a correct solution with heavy guidance.",
            "the post-order solution after hints about the two quantities.",
            "the solution unaided, explained cleanly, with deep-tree recursion addressed.",
        ),
    },
    {
        "slug": "cb-search-for-word-ii",
        "title": "Find Every Word in a Letter Grid",
        "text": "Given a grid of letters and a list of words, return every word that can be spelled by a path of "
                "cells where each next cell is directly up, down, left or right of the previous one, using each "
                "cell at most once per word. Return each found word once, in any order.",
        "signature": "findWords(board: list of lists of characters, words: list of strings) -> list of strings",
        "constraints": ["1 <= rows, columns <= 12", "1 <= words.length <= 3 * 10^4", "1 <= words[i].length <= 10",
                        "board and words contain only uppercase English letters, and the words are all different"],
        "examples": [
            {"input": {"board": [["C", "A", "T"], ["R", "O", "D"], ["E", "G", "S"]],
                       "words": ["CAT", "COD", "DOG", "DOGS", "CART", "GEAR"]},
             "explanation": "CAT runs along the top row, DOG goes from D left to O and down to G, and DOGS "
                            "continues right to S; no path of neighboring cells spells the others."},
            {"input": {"board": [["A", "B"], ["C", "D"]], "words": ["ABDC", "ACB"]},
             "explanation": "ABDC goes around the square, but in ACB the C and B are not next to each other."},
        ],
        "compare": "unordered",
        "diagram": GRID_DIAGRAM,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(board, words):
                trie = {}
                for word in words:
                    node = trie
                    for letter in word:
                        node = node.setdefault(letter, {})
                    node['$'] = word
                rows, columns = len(board), len(board[0])
                found = []

                def search(r, c, parent):
                    letter = board[r][c]
                    node = parent.get(letter)
                    if node is None:
                        return
                    if '$' in node:
                        found.append(node.pop('$'))
                    board[r][c] = '#'
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < rows and 0 <= nc < columns and board[nr][nc] != '#':
                            search(nr, nc, node)
                    board[r][c] = letter

                for r in range(rows):
                    for c in range(columns):
                        search(r, c, trie)
                return found
        """,
        "brute": """
            def solve(board, words):
                rows, columns = len(board), len(board[0])
                def traceable(word):
                    def walk(r, c, i, used):
                        if board[r][c] != word[i]:
                            return False
                        if i == len(word) - 1:
                            return True
                        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                            if 0 <= nr < rows and 0 <= nc < columns and (nr, nc) not in used:
                                if walk(nr, nc, i + 1, used | {(nr, nc)}):
                                    return True
                        return False
                    return any(walk(r, c, 0, {(r, c)}) for r in range(rows) for c in range(columns))
                return [word for word in words if traceable(word)]
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 3), rng.randint(1, 3)
                board = [[rng.choice('ABC') for _ in range(columns)] for _ in range(rows)]
                words = list({''.join(rng.choice('ABC') for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 6))})
                return {'board': board, 'words': words}
        """,
        "brief": make_brief(
            "cb-search-for-word-ii", "Find Every Word in a Letter Grid",
            "Can the candidate search for many words at once by walking a trie alongside the grid DFS, instead of "
            "running a separate search per word.",
            ["**Builds a trie of the words** and runs one DFS per cell that follows the trie.",
             "**Stops a branch as soon as the trie has no matching child.**",
             "**Avoids duplicates** by removing a word from the trie (or marking it) once found, and prunes "
             "emptied trie nodes.",
             "**Discusses complexity** against the per-word approach (O(words x cells x 3^L))."],
            "runs the single-word search for every word with no shared work; reports duplicates; reuses cells.",
            "a trie-guided DFS that is correct, with a rough complexity comparison.",
            "the trie DFS with found-word removal and node pruning, and a clear comparison with the per-word "
            "approach.",
            "Run a backtracking search for each word separately: O(words x cells x 3^L).",
            "Trie of words plus one backtracking DFS from each cell following the trie. O(cells x 3^L) roughly, "
            "independent of the number of words.",
            "Words sharing prefixes (DOG, DOGS); a word appearing along two paths (report once); words longer "
            "than the number of cells.",
            "(rarely asked) a per-word search with understanding of its cost.",
            "the trie approach after a hint.",
            "the trie DFS unaided with pruning and de-duplication.",
        ),
    },
]
