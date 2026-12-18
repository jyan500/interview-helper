"""Batch 1: nine Easy problems. See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-climbing-stairs",
        "title": "Ways Up the Staircase",
        "text": "You are climbing a staircase with n steps. Each move climbs either 1 or 2 steps. Return the number "
                "of distinct sequences of moves that end exactly on the top step.",
        "signature": "countWays(n: integer) -> integer",
        "constraints": ["1 <= n <= 45"],
        "examples": [
            {"input": {"n": 2}, "explanation": "Two single steps, or one double step."},
            {"input": {"n": 3}, "explanation": "The sequences are 1+1+1, 1+2 and 2+1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n):
                previous, current = 1, 1
                for _ in range(n - 1):
                    previous, current = current, previous + current
                return current
        """,
        "brute": """
            def solve(n):
                def count(remaining):
                    if remaining == 0:
                        return 1
                    if remaining < 0:
                        return 0
                    return count(remaining - 1) + count(remaining - 2)
                return count(n)
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(1, 18)}
        """,
        "brief": make_brief(
            "cb-climbing-stairs", "Ways Up the Staircase",
            "Can the candidate spot that the count for n is built from the counts for n-1 and n-2 (the last move is "
            "1 or 2 steps), and turn a naive recursion into a linear computation.",
            ["**Finds the recurrence by reasoning about the last move**, not by recognizing Fibonacci from memory.",
             "**Explains why plain recursion is exponential** (the same subproblems recomputed) and fixes it with "
             "memoization or a bottom-up loop.",
             "**Reduces space to two variables** and states O(n) time, O(1) space.",
             "**Gets the base cases right** (n = 1 and n = 2, or ways(0) = 1)."],
            "lists a few small cases without a rule; or writes the exponential recursion and calls it fine for n = 45.",
            "the recurrence with memoization or a table, correct base cases, O(n) time stated.",
            "derives the recurrence from the last move, gives the O(1)-space loop, and can explain why the naive "
            "recursion is exponential.",
            "Recursively try a 1-step and a 2-step move from each position: O(2^n) time, O(n) stack.",
            "Bottom-up: ways(i) = ways(i-1) + ways(i-2), keeping only the last two values. O(n) time, O(1) space.",
            "n = 1 (one way); n = 2; the largest n (the answer still fits in a 32-bit integer at n = 45).",
            "reaches the memoized or bottom-up version, possibly with a hint about repeated work.",
            "the O(1)-space loop unaided, with complexity and base cases correct.",
            "all of Mid quickly; may generalize (any set of step sizes) or mention the matrix-power O(log n) method.",
        ),
    },
    {
        "slug": "cb-two-integer-sum",
        "title": "Pair With Target Sum",
        "text": "Given a list of integers nums and an integer target, return the indices of the two different "
                "positions whose values add up to target, smaller index first. Exactly one such pair exists.",
        "signature": "pairWithSum(nums: list of integers, target: integer) -> list of two integers",
        "constraints": ["2 <= nums.length <= 10^4", "-10^9 <= nums[i], target <= 10^9",
                        "Exactly one pair of positions adds up to target"],
        "examples": [
            {"input": {"nums": [2, 7, 11, 15], "target": 9}, "explanation": "nums[0] + nums[1] = 2 + 7 = 9."},
            {"input": {"nums": [3, 2, 4], "target": 6},
             "explanation": "nums[1] + nums[2] = 2 + 4 = 6; the 3 can't be used twice."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, target):
                seen = {}
                for i, value in enumerate(nums):
                    if target - value in seen:
                        return [seen[target - value], i]
                    seen[value] = i
        """,
        "brute": """
            def solve(nums, target):
                for i in range(len(nums)):
                    for j in range(i + 1, len(nums)):
                        if nums[i] + nums[j] == target:
                            return [i, j]
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    n = rng.randint(2, 7)
                    nums = [rng.randint(-10, 10) for _ in range(n)]
                    i, j = sorted(rng.sample(range(n), 2))
                    target = nums[i] + nums[j]
                    pairs = [1 for a in range(n) for b in range(a + 1, n) if nums[a] + nums[b] == target]
                    if len(pairs) == 1:
                        return {'nums': nums, 'target': target}
        """,
        "brief": make_brief(
            "cb-two-integer-sum", "Pair With Target Sum",
            "Can the candidate trade space for time: replace the check of every pair with a lookup of each value's "
            "needed partner in a hash map, in a single pass.",
            ["**Starts from the O(n^2) pair check and explains its cost.**",
             "**Uses a hash map from value to index** and looks up target - value before inserting, which is what "
             "stops a value pairing with itself.",
             "**States O(n) time and O(n) space**, and the trade-off against sorting (which loses the indices "
             "unless they are carried along).",
             "**Handles duplicates and negatives** (for example [3, 3] with target 6)."],
            "only the nested loops, or a hash-map version that can use the same position twice.",
            "a correct one-pass or two-pass hash map with complexity stated.",
            "the one-pass map, explains why the lookup comes before the insert, and compares it with "
            "sort-plus-two-pointers.",
            "Check every pair of positions: O(n^2) time, O(1) space.",
            "One pass with a map from value to index: for each value, return the stored index of target - value if "
            "present, else store the value. O(n) time, O(n) space.",
            "Duplicate values that form the pair; negative numbers and zero; the pair at the very end.",
            "reaches the hash map with a nudge and handles the duplicate case.",
            "the one-pass hash map unaided, with complexity and edge cases.",
            "all of Mid quickly; discusses the sorted-input variant and memory trade-offs.",
        ),
    },
    {
        "slug": "cb-is-anagram",
        "title": "Same Letters Check",
        "text": "Given two strings s and t, return true if t contains exactly the same letters as s, each the same "
                "number of times (t is a rearrangement of s), and false otherwise.",
        "signature": "isRearrangement(s: string, t: string) -> boolean",
        "constraints": ["1 <= s.length, t.length <= 5 * 10^4", "s and t contain only lowercase English letters"],
        "examples": [
            {"input": {"s": "anagram", "t": "nagaram"},
             "explanation": "Both have three a's and one each of n, g, r and m."},
            {"input": {"s": "rat", "t": "car"}, "explanation": "t has a c and no t, unlike s."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s, t):
                if len(s) != len(t):
                    return False
                counts = {}
                for letter in s:
                    counts[letter] = counts.get(letter, 0) + 1
                for letter in t:
                    if counts.get(letter, 0) == 0:
                        return False
                    counts[letter] -= 1
                return True
        """,
        "brute": """
            def solve(s, t):
                return sorted(s) == sorted(t)
        """,
        "random_input": """
            def random_input(rng):
                s = ''.join(rng.choice('abc') for _ in range(rng.randint(1, 6)))
                if rng.random() < 0.5:
                    letters = list(s)
                    rng.shuffle(letters)
                    t = ''.join(letters)
                else:
                    t = ''.join(rng.choice('abc') for _ in range(rng.randint(1, 6)))
                return {'s': s, 't': t}
        """,
        "brief": make_brief(
            "cb-is-anagram", "Same Letters Check",
            "Can the candidate compare two multisets of characters efficiently, choosing between sorting and "
            "counting and knowing what each costs.",
            ["**Counts letters** with a map or a 26-slot array and compares the counts, or sorts both strings, and "
             "can say which is faster and why.",
             "**Checks lengths first** as a cheap early exit.",
             "**States complexity:** O(n) time with counting (O(1) extra space for a fixed alphabet), "
             "O(n log n) with sorting.",
             "**Knows what changes for Unicode input** (a map instead of a fixed array)."],
            "compares only the sets of letters (ignoring counts), or checks each letter of t against s with no "
            "regard to how many times it appears.",
            "a correct sort-based or count-based solution with complexity stated.",
            "the counting solution with the length check, O(n)/O(1) reasoning, and the Unicode discussion.",
            "Sort both strings and compare: O(n log n) time.",
            "Count each letter of s, subtract the letters of t, fail on any count going below zero (after a length "
            "check). O(n) time, O(1) space for 26 letters.",
            "Different lengths; the same letters in different amounts ('aab' vs 'abb'); one-letter strings.",
            "either correct approach, with its complexity.",
            "the counting approach unaided, with the length check.",
            "all of Mid quickly, plus the Unicode or streaming variant.",
        ),
    },
    {
        "slug": "cb-search-insert-position",
        "title": "Sorted Insert Position",
        "text": "Given a list nums of distinct integers sorted in increasing order and an integer target, return the "
                "index of target if it is in nums. Otherwise, return the index where target would be inserted to "
                "keep nums sorted. Your solution must run in O(log n) time.",
        "signature": "insertPosition(nums: list of integers, target: integer) -> integer",
        "constraints": ["1 <= nums.length <= 10^4", "-10^4 <= nums[i], target <= 10^4",
                        "nums is sorted in increasing order with no duplicates"],
        "examples": [
            {"input": {"nums": [1, 3, 5, 6], "target": 5}, "explanation": "5 is at index 2."},
            {"input": {"nums": [1, 3, 5, 6], "target": 2},
             "explanation": "2 belongs between 1 and 3, which is index 1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, target):
                low, high = 0, len(nums)
                while low < high:
                    middle = (low + high) // 2
                    if nums[middle] < target:
                        low = middle + 1
                    else:
                        high = middle
                return low
        """,
        "brute": """
            def solve(nums, target):
                for i, value in enumerate(nums):
                    if value >= target:
                        return i
                return len(nums)
        """,
        "random_input": """
            def random_input(rng):
                nums = sorted(rng.sample(range(-15, 15), rng.randint(1, 8)))
                return {'nums': nums, 'target': rng.randint(-17, 17)}
        """,
        "brief": make_brief(
            "cb-search-insert-position", "Sorted Insert Position",
            "Can the candidate write a correct binary search, with the right loop condition and bounds, that "
            "returns the first position whose value is at least the target.",
            ["**Frames it as 'first index with value >= target'**, which covers both the found and the not-found "
             "case with one search.",
             "**Keeps a clear invariant** for low and high and picks a matching loop condition (low < high with "
             "high = n, or low <= high with high = n - 1).",
             "**Handles both ends:** target below every value (0) and above every value (n).",
             "**States O(log n) time and O(1) space.**"],
            "a linear scan despite the O(log n) requirement, or a binary search that loops forever or is off by one "
            "at the ends.",
            "a correct binary search with minor fumbling on bounds, fixed while tracing an example.",
            "a clean binary search with a stated invariant, both ends handled, and the examples traced.",
            "Scan from the left for the first value >= target: O(n).",
            "Binary search for the first index whose value is >= target (lower bound). O(log n) time, O(1) space.",
            "Target smaller than all values (0); larger than all (n); a one-element list; target equal to the "
            "first or last value.",
            "a working binary search, possibly with help on the bounds.",
            "a correct binary search unaided, with both ends handled.",
            "all of Mid, with the invariant explained and the lower-bound idea named as reusable.",
        ),
    },
    {
        "slug": "cb-island-perimeter",
        "title": "Island Shoreline Length",
        "text": "grid is a rectangle of cells where 1 is land and 0 is water. The land cells form one island: every "
                "land cell can reach every other through land cells that are up, down, left or right of each "
                "other. Each cell is a 1 by 1 square. Return the island's perimeter: the number of cell sides with "
                "land on one side and water or the edge of the grid on the other. In the pictures, # is land and . "
                "is water.",
        "signature": "islandPerimeter(grid: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 100", "grid[r][c] is 0 or 1",
                        "There is at least one land cell, and all land cells are connected"],
        "examples": [
            {"input": {"grid": [[0, 1, 0, 0], [1, 1, 1, 0], [0, 1, 0, 0], [1, 1, 0, 0]]},
             "explanation": "The 7 land cells have 28 sides, and 12 of them face another land cell, leaving 16."},
            {"input": {"grid": [[1, 1], [1, 0]]},
             "explanation": "The 3 land cells have 12 sides, and 4 of them face another land cell, leaving 8."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(grid):
                return '\\n'.join(' '.join('#' if cell else '.' for cell in row) for row in grid)
        """,
        "diagram_examples": [0, 1],
        "solve": """
            def solve(grid):
                land = shared = 0
                for r in range(len(grid)):
                    for c in range(len(grid[0])):
                        if grid[r][c]:
                            land += 1
                            if r + 1 < len(grid) and grid[r + 1][c]:
                                shared += 1
                            if c + 1 < len(grid[0]) and grid[r][c + 1]:
                                shared += 1
                return 4 * land - 2 * shared
        """,
        "brute": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                total = 0
                for r in range(rows):
                    for c in range(columns):
                        if not grid[r][c]:
                            continue
                        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nr, nc = r + dr, c + dc
                            if not (0 <= nr < rows and 0 <= nc < columns) or not grid[nr][nc]:
                                total += 1
                return total
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 5), rng.randint(1, 5)
                grid = [[0] * columns for _ in range(rows)]
                r, c = rng.randrange(rows), rng.randrange(columns)
                grid[r][c] = 1
                cells = [(r, c)]
                for _ in range(rng.randint(0, rows * columns)):
                    r, c = rng.choice(cells)
                    dr, dc = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < columns and not grid[nr][nc]:
                        grid[nr][nc] = 1
                        cells.append((nr, nc))
                return {'grid': grid}
        """,
        "brief": make_brief(
            "cb-island-perimeter", "Island Shoreline Length",
            "Can the candidate turn a geometric description into a counting rule over a grid, without reaching for "
            "a graph traversal the problem doesn't need.",
            ["**Counts exposed sides per land cell**, checking all four neighbors and treating the grid edge as "
             "water.",
             "**Or uses the shortcut** 4 x land - 2 x shared edges, and explains why each shared edge removes two "
             "sides.",
             "**Bounds-checks neighbors** correctly on every side of the grid.",
             "**States O(rows x columns) time and O(1) space**, and knows a DFS would work but isn't needed."],
            "counts land cells or only counts sides facing water but not the grid edge; index errors at the edges.",
            "a correct neighbor-counting pass with complexity stated.",
            "a correct pass with the 4 x land - 2 x shared insight, clean bounds handling, and a note that no "
            "traversal is needed.",
            "DFS or BFS from any land cell, adding 1 for every step that leaves the island or the grid: "
            "O(rows x columns).",
            "One pass over the grid: for each land cell add 4 and subtract 2 for each land neighbor below or to "
            "the right. O(rows x columns) time, O(1) space.",
            "A single land cell (4); land on the grid's edge; a one-row or one-column grid; a fully land grid.",
            "a correct neighbor-counting solution, possibly via DFS.",
            "the single-pass count unaided, with edges handled.",
            "all of Mid, with the shared-edge formula and a clear reason a traversal isn't required.",
        ),
    },
    {
        "slug": "cb-find-the-town-judge",
        "title": "Find the Trusted Person",
        "text": "There are n people labeled 1 to n. Each pair [a, b] in trust means person a trusts person b. A "
                "person is the judge if they trust nobody and every other person trusts them. Return the judge's "
                "label, or -1 if no one is the judge.",
        "signature": "findJudge(n: integer, trust: list of pairs of integers [a, b]) -> integer",
        "constraints": ["1 <= n <= 1000", "0 <= trust.length <= 10^4", "1 <= a, b <= n and a != b",
                        "No pair appears twice"],
        "examples": [
            {"input": {"n": 2, "trust": [[1, 2]]},
             "explanation": "Person 2 trusts no one and is trusted by person 1, the only other person."},
            {"input": {"n": 3, "trust": [[1, 3], [2, 3], [3, 1]]},
             "explanation": "Person 3 is trusted by everyone else but trusts person 1, so there is no judge."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n, trust):
                score = [0] * (n + 1)
                for a, b in trust:
                    score[a] -= 1
                    score[b] += 1
                for person in range(1, n + 1):
                    if score[person] == n - 1:
                        return person
                return -1
        """,
        "brute": """
            def solve(n, trust):
                pairs = set(map(tuple, trust))
                for person in range(1, n + 1):
                    trusts_nobody = all((person, other) not in pairs for other in range(1, n + 1))
                    trusted_by_all = all((other, person) in pairs for other in range(1, n + 1) if other != person)
                    if trusts_nobody and trusted_by_all:
                        return person
                return -1
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 5)
                all_pairs = [[a, b] for a in range(1, n + 1) for b in range(1, n + 1) if a != b]
                if rng.random() < 0.5 and n > 1:
                    judge = rng.randint(1, n)
                    trust = [[a, judge] for a in range(1, n + 1) if a != judge]
                    others = [p for p in all_pairs if p[0] != judge and p[1] != judge]
                    trust += rng.sample(others, rng.randint(0, len(others)))
                else:
                    trust = rng.sample(all_pairs, rng.randint(0, len(all_pairs)))
                rng.shuffle(trust)
                return {'n': n, 'trust': trust}
        """,
        "brief": make_brief(
            "cb-find-the-town-judge", "Find the Trusted Person",
            "Can the candidate model the trust relation as a directed graph and see that in-degree and out-degree "
            "counts are enough, with no traversal.",
            ["**Reads the conditions as degrees:** out-degree 0 and in-degree n - 1.",
             "**Uses one score array** (in minus out) or two count arrays in a single pass over the pairs.",
             "**Explains why at most one judge can exist.**",
             "**States O(n + trust) time and O(n) space**, and handles n = 1 with no pairs (person 1 is the "
             "judge)."],
            "builds full adjacency and checks every person against every other; misses the 'trusts nobody' "
            "condition; wrong on n = 1.",
            "a correct degree-counting solution with complexity stated.",
            "the single score array, the uniqueness argument, and the n = 1 edge case unprompted.",
            "For each person, check every other person in a set of pairs: O(n^2).",
            "Count in-degree minus out-degree per person; the judge is the person whose score is n - 1. "
            "O(n + trust) time, O(n) space.",
            "n = 1 with no pairs (answer 1); a person trusted by all but who trusts someone; everyone trusting "
            "each other.",
            "a correct counting solution, possibly with two arrays.",
            "degree counting unaided with the n = 1 case.",
            "all of Mid, the single-score trick, and why the judge is unique.",
        ),
    },
    {
        "slug": "cb-last-stone-weight",
        "title": "Smash the Heaviest Stones",
        "text": "You are given the weights of some stones. Repeatedly take the two heaviest stones and smash them "
                "together. If they weigh the same, both are destroyed; otherwise the lighter one is destroyed and "
                "the heavier one's weight drops by the lighter one's weight. Stop when at most one stone is left, "
                "and return its weight, or 0 if no stone is left.",
        "signature": "lastStoneWeight(stones: list of integers) -> integer",
        "constraints": ["1 <= stones.length <= 30", "1 <= stones[i] <= 1000"],
        "examples": [
            {"input": {"stones": [2, 7, 4, 1, 8, 1]},
             "explanation": "8 and 7 leave 1, then 4 and 2 leave 2, then 2 and 1 leave 1, then 1 and 1 destroy each "
                            "other, leaving one stone of weight 1."},
            {"input": {"stones": [3, 3]}, "explanation": "The two stones weigh the same, so both are destroyed."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(stones):
                heap = [-stone for stone in stones]
                heapq.heapify(heap)
                while len(heap) > 1:
                    first = -heapq.heappop(heap)
                    second = -heapq.heappop(heap)
                    if first != second:
                        heapq.heappush(heap, -(first - second))
                return -heap[0] if heap else 0
        """,
        "brute": """
            def solve(stones):
                stones = list(stones)
                while len(stones) > 1:
                    stones.sort()
                    first = stones.pop()
                    second = stones.pop()
                    if first != second:
                        stones.append(first - second)
                return stones[0] if stones else 0
        """,
        "random_input": """
            def random_input(rng):
                return {'stones': [rng.randint(1, 10) for _ in range(rng.randint(1, 8))]}
        """,
        "brief": make_brief(
            "cb-last-stone-weight", "Smash the Heaviest Stones",
            "Can the candidate recognize a 'repeatedly take the largest' process and use a max-heap instead of "
            "re-sorting.",
            ["**Simulates the rules exactly**, including the equal-weight case and pushing the remainder back.",
             "**Chooses a max-heap** and explains why re-sorting each round is wasteful.",
             "**Handles languages with only a min-heap** (negating weights).",
             "**States O(n log n) time and O(n) space.**"],
            "smashes stones in input order or only once; mishandles the equal case; returns the wrong value when "
            "nothing is left.",
            "a correct simulation with sorting each round, or a heap with complexity stated.",
            "the heap simulation with the min-heap negation explained and correct handling of the empty end.",
            "Sort, smash the two largest, insert the remainder, repeat: O(n^2 log n).",
            "Max-heap: pop two, push the difference if non-zero, until at most one remains. O(n log n) time, "
            "O(n) space.",
            "A single stone; all stones equal; every pair cancelling (answer 0).",
            "a correct simulation, sorting each time is acceptable.",
            "the heap solution with complexity.",
            "all of Mid quickly, noting the min-heap negation and why a heap fits 'repeatedly take the max'.",
        ),
    },
    {
        "slug": "cb-meeting-schedule",
        "title": "Attend Every Meeting",
        "text": "Given a list of meetings [start, end], return true if one person could attend all of them, which "
                "means no two meetings overlap. A meeting that ends exactly when another starts does not overlap "
                "it: [1, 3] and [3, 5] can both be attended.",
        "signature": "canAttendAll(meetings: list of pairs of integers [start, end]) -> boolean",
        "constraints": ["0 <= meetings.length <= 10^4", "0 <= start < end <= 10^6"],
        "examples": [
            {"input": {"meetings": [[0, 30], [5, 10], [15, 20]]},
             "explanation": "[0, 30] overlaps both [5, 10] and [15, 20]."},
            {"input": {"meetings": [[7, 10], [2, 4]]}, "explanation": "[2, 4] ends before [7, 10] starts."},
        ],
        "compare": "exact",
        "solve": """
            def solve(meetings):
                ordered = sorted(meetings)
                for i in range(1, len(ordered)):
                    if ordered[i][0] < ordered[i - 1][1]:
                        return False
                return True
        """,
        "brute": """
            def solve(meetings):
                for i in range(len(meetings)):
                    for j in range(i + 1, len(meetings)):
                        a, b = meetings[i], meetings[j]
                        if a[0] < b[1] and b[0] < a[1]:
                            return False
                return True
        """,
        "random_input": """
            def random_input(rng):
                meetings = []
                for _ in range(rng.randint(0, 5)):
                    start = rng.randint(0, 20)
                    meetings.append([start, start + rng.randint(1, 5)])
                return {'meetings': meetings}
        """,
        "brief": make_brief(
            "cb-meeting-schedule", "Attend Every Meeting",
            "Can the candidate see that after sorting by start time, only neighbors need comparing, and apply the "
            "stated boundary rule (touching is fine) exactly.",
            ["**Sorts by start and compares each meeting with the previous one's end**, and explains why "
             "non-neighbors can't overlap if neighbors don't.",
             "**Uses a strict comparison** (start < previous end) to match the rule that touching meetings don't "
             "overlap.",
             "**States O(n log n) time** for the sort and O(1) extra space (beyond the sort).",
             "**Handles zero or one meeting.**"],
            "compares meetings in input order without sorting; or treats touching meetings as overlapping.",
            "sort and neighbor check, correct comparison, complexity stated.",
            "all of Good plus the argument for why neighbors suffice and clean edge cases.",
            "Compare every pair: O(n^2).",
            "Sort by start; return false if any meeting starts before the previous one ends. O(n log n) time.",
            "No meetings (true); back-to-back meetings (true); one meeting nested inside another; identical "
            "meetings.",
            "the sorted neighbor check, possibly with help on the boundary.",
            "the sorted check unaided, boundary right.",
            "all of Mid, and can extend to counting rooms needed (a heap or a sweep).",
        ),
    },
    {
        "slug": "cb-reverse-a-linked-list",
        "title": "Reverse a Singly Linked List",
        "text": "Given the head of a singly linked list, reverse the list in place and return the new head.",
        "signature": "reverseList(head: head node of a singly linked list) -> head node of the reversed list",
        "constraints": ["The examples write a linked list as its values from head to tail",
                        "The list has between 0 and 5000 nodes", "-5000 <= node value <= 5000"],
        "examples": [
            {"input": {"head": [1, 2, 3, 4, 5]},
             "explanation": "The last node, 5, becomes the head, and every link points the other way."},
            {"input": {"head": [1, 2]}, "explanation": "Node 2 now points to node 1, which points to nothing."},
        ],
        "compare": "exact",
        "solve": """
            def solve(head):
                # nodes as [value, next]; reverse the links, then read the values back out
                nodes = None
                for value in reversed(head):
                    nodes = [value, nodes]
                previous = None
                current = nodes
                while current is not None:
                    following = current[1]
                    current[1] = previous
                    previous = current
                    current = following
                values = []
                while previous is not None:
                    values.append(previous[0])
                    previous = previous[1]
                return values
        """,
        "brute": """
            def solve(head):
                return list(reversed(head))
        """,
        "random_input": """
            def random_input(rng):
                return {'head': [rng.randint(-9, 9) for _ in range(rng.randint(0, 7))]}
        """,
        "brief": make_brief(
            "cb-reverse-a-linked-list", "Reverse a Singly Linked List",
            "Can the candidate manipulate pointers safely: reverse links in one pass without losing the rest of "
            "the list.",
            ["**Keeps three references** (previous, current, next) and explains why the next node must be saved "
             "before the link is flipped.",
             "**Returns the right head** (the old tail) and leaves the old head pointing at nothing.",
             "**Can also do it recursively** and explain the O(n) stack cost.",
             "**States O(n) time and O(1) space** for the iterative version."],
            "copies values into an array and rebuilds a new list without explaining the in-place requirement; "
            "loses the remainder of the list; returns the old head.",
            "a correct iterative reversal with complexity stated, maybe after tracing a bug.",
            "a clean iterative reversal traced on the example, plus the recursive version and its stack cost.",
            "Copy the values out, then rebuild or overwrite in reverse: O(n) time, O(n) extra space.",
            "Iterate once, pointing each node at the previous one. O(n) time, O(1) space.",
            "An empty list; a single node; two nodes.",
            "a correct reversal, possibly with help on the pointer order.",
            "the iterative version unaided, with complexity and edge cases.",
            "both versions, with the space trade-off, quickly and cleanly.",
        ),
    },
]
