"""Batch 15: ten Medium problems (weighted graphs and 1-D dynamic programming). See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-path-with-minimum-effort",
        "title": "Least-Effort Route",
        "text": "heights is a grid of cell heights. You travel from the top-left cell to the bottom-right cell, moving "
                "up, down, left or right. A route's effort is the largest absolute height difference between two "
                "consecutive cells on it. Return the smallest effort of any route.",
        "signature": "minimumEffort(heights: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 100", "1 <= heights[r][c] <= 10^6"],
        "examples": [
            {"input": {"heights": [[1, 3, 1], [6, 5, 2], [4, 4, 3]]},
             "explanation": "Along the top row and down the right column, 1, 3, 1, 2, 3, no step changes height by "
                            "more than 2."},
            {"input": {"heights": [[1, 10]]}, "explanation": "The only route is one step from 1 to 10."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(heights):
                return draw_grid(heights)
        """,
        "diagram_examples": [0],
        "solve": """
            import heapq

            def solve(heights):
                rows, columns = len(heights), len(heights[0])
                best = {(0, 0): 0}
                heap = [(0, 0, 0)]
                while heap:
                    effort, r, c = heapq.heappop(heap)
                    if (r, c) == (rows - 1, columns - 1):
                        return effort
                    if effort > best[(r, c)]:
                        continue
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < rows and 0 <= nc < columns:
                            step = max(effort, abs(heights[nr][nc] - heights[r][c]))
                            if step < best.get((nr, nc), float('inf')):
                                best[(nr, nc)] = step
                                heapq.heappush(heap, (step, nr, nc))
        """,
        "brute": """
            def solve(heights):
                rows, columns = len(heights), len(heights[0])
                limit = 0
                while True:
                    seen, stack = {(0, 0)}, [(0, 0)]
                    while stack:
                        r, c = stack.pop()
                        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                            if 0 <= nr < rows and 0 <= nc < columns and (nr, nc) not in seen \\
                                    and abs(heights[nr][nc] - heights[r][c]) <= limit:
                                seen.add((nr, nc))
                                stack.append((nr, nc))
                    if (rows - 1, columns - 1) in seen:
                        return limit
                    limit += 1
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'heights': [[rng.randint(1, 9) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-path-with-minimum-effort", "Least-Effort Route",
            "Can the candidate recognize a minimax path and adapt Dijkstra (max instead of sum), or binary search "
            "the effort with BFS.",
            ["**Restates effort as the largest step on the route** and the goal as minimizing it.",
             "**Dijkstra with max**: a cell's cost is the max of the path cost so far and the step into it.",
             "**Or binary search the effort** with a reachability check, or union-find over sorted edges.",
             "**States O(rows x columns x log(rows x columns))** for Dijkstra."],
            "plain BFS by steps; greedy lowest neighbor; sums differences.",
            "a correct binary search plus BFS, or modified Dijkstra.",
            "modified Dijkstra with the stale-entry check, and one alternative compared.",
            "Try each effort limit from 0 up with a reachability search.",
            "Dijkstra keyed by the largest step so far. O(RC log(RC)).",
            "A single cell (0); one row; equal heights everywhere.",
            "a working approach with hints.",
            "modified Dijkstra or binary search unaided.",
            "all of Mid with the alternatives compared.",
        ),
    },
    {
        "slug": "cb-min-cost-to-connect-points",
        "title": "Cheapest Way to Connect Points",
        "text": "points[i] = [x, y] is a point on a grid. Connecting two points costs their Manhattan distance, "
                "|x1 - x2| + |y1 - y2|. Return the smallest total cost to connect all points, so that there is exactly "
                "one path of connections between any two of them.",
        "signature": "minConnectCost(points: list of pairs of integers [x, y]) -> integer",
        "constraints": ["1 <= points.length <= 1000", "-10^6 <= x, y <= 10^6", "All points are different"],
        "examples": [
            {"input": {"points": [[0, 0], [1, 1], [3, 0]]},
             "explanation": "Connecting (0, 0) to (1, 1) costs 2, and (1, 1) to (3, 0) costs 3, for 5 in total."},
            {"input": {"points": [[5, 5]]}, "explanation": "A single point needs no connections."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(points):
                return '' if len({tuple(p) for p in points}) == len(points) else 'repeated point'
        """,
        "solve": """
            def solve(points):
                n = len(points)
                in_tree = [False] * n
                best = [float('inf')] * n
                best[0] = 0
                total = 0
                for _ in range(n):
                    i = min((j for j in range(n) if not in_tree[j]), key=lambda j: best[j])
                    in_tree[i] = True
                    total += best[i]
                    for j in range(n):
                        if not in_tree[j]:
                            cost = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
                            best[j] = min(best[j], cost)
                return total
        """,
        "brute": """
            def solve(points):
                n = len(points)
                edges = sorted((abs(a[0] - b[0]) + abs(a[1] - b[1]), i, j)
                               for i, a in enumerate(points) for j, b in enumerate(points) if i < j)
                parent = list(range(n))
                def find(x):
                    while parent[x] != x:
                        x = parent[x]
                    return x
                total = 0
                for cost, i, j in edges:
                    ri, rj = find(i), find(j)
                    if ri != rj:
                        parent[ri] = rj
                        total += cost
                return total
        """,
        "random_input": """
            def random_input(rng):
                points = list({(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(rng.randint(1, 7))})
                return {'points': [list(p) for p in points]}
        """,
        "brief": make_brief(
            "cb-min-cost-to-connect-points", "Cheapest Way to Connect Points",
            "Can the candidate recognize a minimum spanning tree on a complete graph and pick Prim's or Kruskal's "
            "with the right complexity.",
            ["**Frames it as an MST** over all pairs with Manhattan weights.",
             "**Prim's with an O(n^2) array** suits the dense complete graph; Kruskal's needs O(n^2 log n) to "
             "sort all edges.",
             "**Explains why** one path between any two points means a tree.",
             "**States complexity** for the chosen algorithm."],
            "greedy nearest-neighbor chain; connects each point to its closest point (may be disconnected).",
            "a correct Kruskal's or Prim's with complexity.",
            "Prim's O(n^2) with the dense-graph reasoning, compared with Kruskal's.",
            "Kruskal's over all O(n^2) edges with union-find: O(n^2 log n).",
            "Prim's with a plain array of best distances. O(n^2) time, O(n) space.",
            "One point (0); collinear points; duplicate distances.",
            "an MST with guidance.",
            "Kruskal's or Prim's unaided.",
            "Prim's O(n^2) with the trade-off explained.",
        ),
    },
    {
        "slug": "cb-cheapest-flight-path",
        "title": "Cheapest Flight With Limited Stops",
        "text": "There are n cities labeled 0 to n - 1. flights[i] = [from, to, price] is a one-way flight. Return the "
                "cheapest total price to travel from src to dst using at most k stops (cities visited in between), "
                "or -1 if no such route exists.",
        "signature": "cheapestFlight(n: integer, flights: list of triples [from, to, price], src: integer, dst: "
                     "integer, k: integer) -> integer",
        "constraints": ["1 <= n <= 100", "0 <= flights.length <= n(n - 1)", "from != to, and no flight repeats",
                        "1 <= price <= 10^4", "0 <= src, dst, k < n", "src != dst"],
        "examples": [
            {"input": {"n": 3, "flights": [[0, 1, 50], [1, 2, 50], [0, 2, 200]], "src": 0, "dst": 2, "k": 1},
             "explanation": "Flying through city 1 costs 50 + 50 = 100 with one stop."},
            {"input": {"n": 3, "flights": [[0, 1, 50], [1, 2, 50], [0, 2, 200]], "src": 0, "dst": 2, "k": 0},
             "explanation": "With no stops allowed, only the direct flight for 200 works."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n, flights, src, dst, k):
                infinity = float('inf')
                cost = [infinity] * n
                cost[src] = 0
                for _ in range(k + 1):
                    updated = list(cost)
                    for start, end, price in flights:
                        if cost[start] + price < updated[end]:
                            updated[end] = cost[start] + price
                    cost = updated
                return -1 if cost[dst] == infinity else cost[dst]
        """,
        "brute": """
            def solve(n, flights, src, dst, k):
                out = {}
                for start, end, price in flights:
                    out.setdefault(start, []).append((end, price))
                best = [None]
                def fly(city, spent, stops, visited):
                    if city == dst:
                        if best[0] is None or spent < best[0]:
                            best[0] = spent
                        return
                    if stops > k:
                        return
                    for nxt, price in out.get(city, []):
                        if nxt not in visited:
                            fly(nxt, spent + price, stops + (nxt != dst), visited | {nxt})
                fly(src, 0, 0, {src})
                return -1 if best[0] is None else best[0]
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(2, 5)
                pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
                flights = [[a, b, rng.randint(1, 9)] for a, b in rng.sample(pairs, rng.randint(0, len(pairs)))]
                src, dst = rng.sample(range(n), 2)
                return {'n': n, 'flights': flights, 'src': src, 'dst': dst, 'k': rng.randint(0, n - 1)}
        """,
        "brief": make_brief(
            "cb-cheapest-flight-path", "Cheapest Flight With Limited Stops",
            "Can the candidate handle a shortest path with a hop limit, where plain Dijkstra is wrong without "
            "tracking stops.",
            ["**Bellman-Ford for k + 1 rounds**, copying costs each round so a round adds at most one flight.",
             "**Or BFS by levels / Dijkstra on (city, stops)** states.",
             "**Explains why plain Dijkstra fails**: a cheaper route with more stops can block a valid one.",
             "**States O(k x flights)** for Bellman-Ford."],
            "plain Dijkstra ignoring the stop limit; Bellman-Ford without the per-round copy.",
            "a correct bounded Bellman-Ford or state-based search.",
            "bounded Bellman-Ford with the copy explained and the Dijkstra pitfall shown.",
            "Enumerate every route with at most k stops: exponential.",
            "Bellman-Ford for k + 1 rounds with a copied cost array. O(k x E).",
            "k = 0 (direct only); unreachable destination; a cheaper route needing too many stops.",
            "a working approach with hints.",
            "bounded Bellman-Ford unaided.",
            "all of Mid with the Dijkstra variant compared.",
        ),
    },
    {
        "slug": "cb-house-robber-ii",
        "title": "Non-Adjacent Rewards in a Circle",
        "text": "Tasks are arranged in a circle, so the first and last are next to each other, and task i pays nums[i]. "
                "You may take any set of tasks, but never two that are next to each other. Return the largest total.",
        "signature": "maxCircleReward(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 100", "0 <= nums[i] <= 1000"],
        "examples": [
            {"input": {"nums": [4, 1, 2, 7]},
             "explanation": "4 and 7 are next to each other in the circle, so 1 + 7 = 8 is best."},
            {"input": {"nums": [5]}, "explanation": "A single task can be taken."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                def line(values):
                    skip = take = 0
                    for value in values:
                        skip, take = max(skip, take), skip + value
                    return max(skip, take)
                if len(nums) == 1:
                    return nums[0]
                return max(line(nums[1:]), line(nums[:-1]))
        """,
        "brute": """
            from itertools import product

            def solve(nums):
                n, best = len(nums), 0
                for choice in product((0, 1), repeat=n):
                    if n > 1 and any(choice[i] and choice[(i + 1) % n] for i in range(n)):
                        continue
                    best = max(best, sum(v for v, c in zip(nums, choice) if c))
                return best
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 9) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-house-robber-ii", "Non-Adjacent Rewards in a Circle",
            "Can the candidate break the circle into two line problems (without the first, or without the last).",
            ["**Runs the line DP twice**: excluding the first task, and excluding the last.",
             "**Explains why** the first and last can't both be taken, so one of them is always excluded.",
             "**Handles a single task.** O(n) time, O(1) space."],
            "runs the line DP once and allows first and last together.",
            "the two-pass solution with the single-task case.",
            "the two-pass solution with a clear argument.",
            "Try every valid subset around the circle: O(2^n).",
            "Line DP on nums[1:] and nums[:-1], take the larger. O(n).",
            "One task; two tasks; first and last being the largest.",
            "the two-pass idea with a hint.",
            "the two passes unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-longest-palindromic-substring",
        "title": "Longest Palindrome Inside a String",
        "text": "Given a string s, return its longest substring that reads the same forward and backward. If several "
                "are equally long, return the one that starts first.",
        "signature": "longestPalindrome(s: string) -> string",
        "constraints": ["1 <= s.length <= 1000", "s contains only English letters and digits"],
        "examples": [
            {"input": {"s": "xabay"}, "explanation": "aba is the longest palindrome inside xabay."},
            {"input": {"s": "abcd"},
             "explanation": "Every palindrome here is one letter long, and a comes first."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                best_start, best_length = 0, 1
                for center in range(2 * len(s) - 1):
                    left, right = center // 2, center // 2 + center % 2
                    while left >= 0 and right < len(s) and s[left] == s[right]:
                        left -= 1
                        right += 1
                    length = right - left - 1
                    start = left + 1
                    if length > best_length or (length == best_length and start < best_start):
                        best_start, best_length = start, length
                return s[best_start:best_start + best_length]
        """,
        "brute": """
            def solve(s):
                for length in range(len(s), 0, -1):
                    for start in range(len(s) - length + 1):
                        piece = s[start:start + length]
                        if piece == piece[::-1]:
                            return piece
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('ab1') for _ in range(rng.randint(1, 9)))}
        """,
        "brief": make_brief(
            "cb-longest-palindromic-substring", "Longest Palindrome Inside a String",
            "Can the candidate expand around every center (odd and even) for O(n^2) time and O(1) space.",
            ["**Expands around 2n - 1 centers**, covering odd and even lengths.",
             "**Tracks the best start and length**, applying the earliest-start tie rule.",
             "**States O(n^2) time, O(1) space**; may mention the O(n^2)-space DP and Manacher's O(n)."],
            "checks every substring for O(n^3); handles only odd lengths.",
            "expand-around-center or DP, correct, with complexity.",
            "expand-around-center with both parities and the tie rule, plus Manacher's mentioned.",
            "Check every substring from longest to shortest: O(n^3).",
            "Expand around each of the 2n - 1 centers. O(n^2) time, O(1) space.",
            "A single character; all equal characters; even-length palindromes; no repeat at all.",
            "a correct O(n^2) solution with help on even lengths.",
            "expand-around-center unaided.",
            "all of Mid plus Manacher's idea.",
        ),
    },
    {
        "slug": "cb-palindromic-substrings",
        "title": "Count Palindromic Substrings",
        "text": "Given a string s, return how many of its substrings read the same forward and backward. Substrings at "
                "different positions count separately, even if they are equal.",
        "signature": "countPalindromes(s: string) -> integer",
        "constraints": ["1 <= s.length <= 1000", "s contains only lowercase English letters"],
        "examples": [
            {"input": {"s": "aba"}, "explanation": "The palindromes are a, b, a and aba."},
            {"input": {"s": "abba"}, "explanation": "The four single letters, bb and abba make 6."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                count = 0
                for center in range(2 * len(s) - 1):
                    left, right = center // 2, center // 2 + center % 2
                    while left >= 0 and right < len(s) and s[left] == s[right]:
                        count += 1
                        left -= 1
                        right += 1
                return count
        """,
        "brute": """
            def solve(s):
                return sum(1 for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1])
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('ab') for _ in range(rng.randint(1, 9)))}
        """,
        "brief": make_brief(
            "cb-palindromic-substrings", "Count Palindromic Substrings",
            "Can the candidate count palindromes by expanding around centers, counting one per successful "
            "expansion step.",
            ["**Expands around each center**, adding one for every palindrome found while expanding.",
             "**Covers odd and even centers.**",
             "**States O(n^2) time and O(1) space**; may present the boolean DP table instead."],
            "counts distinct palindromes instead of all; misses even-length ones.",
            "a correct expansion or DP solution.",
            "expansion with the per-step counting explained.",
            "Check every substring: O(n^3).",
            "Expand around each center, counting each expansion. O(n^2) time, O(1) space.",
            "All equal letters (n(n+1)/2); a single letter; no repeated letters (n).",
            "a correct solution with help.",
            "expansion around centers unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-decode-ways",
        "title": "Ways to Decode Digits",
        "text": "Letters are encoded as numbers: A = 1, B = 2, ..., Z = 26. Given a string of digits, return the number "
                "of ways to split it into numbers from 1 to 26, each written without a leading zero (so \"06\" is not "
                "allowed), which is the number of ways to decode it. Return 0 if there is none.",
        "signature": "numDecodings(s: string) -> integer",
        "constraints": ["1 <= s.length <= 100", "s contains only digits", "The answer fits in a 32-bit integer"],
        "examples": [
            {"input": {"s": "1112"},
             "explanation": "1 1 1 2, 11 1 2, 1 11 2, 1 1 12 and 11 12 are the five splits."},
            {"input": {"s": "60"}, "explanation": "6 must be followed by 0 alone, which is not a valid number."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s):
                previous, current = 1, 1 if s[0] != '0' else 0
                for i in range(1, len(s)):
                    ways = current if s[i] != '0' else 0
                    if s[i - 1] != '0' and 10 <= int(s[i - 1:i + 1]) <= 26:
                        ways += previous
                    previous, current = current, ways
                return current
        """,
        "brute": """
            def solve(s):
                def count(rest):
                    if rest == '':
                        return 1
                    total = 0
                    if rest[0] != '0':
                        total += count(rest[1:])
                        if len(rest) >= 2 and int(rest[:2]) <= 26:
                            total += count(rest[2:])
                    return total
                return count(s)
        """,
        "random_input": """
            def random_input(rng):
                return {'s': ''.join(rng.choice('0112269') for _ in range(rng.randint(1, 9)))}
        """,
        "brief": make_brief(
            "cb-decode-ways", "Ways to Decode Digits",
            "Can the candidate set up a Fibonacci-like DP with careful handling of zeros.",
            ["**dp[i] = ways to decode the first i digits**: add dp[i-1] if digit i is 1-9, and dp[i-2] if the "
             "last two digits form 10-26.",
             "**Handles zeros**: '0' can't stand alone and can't lead a two-digit number.",
             "**Compresses to two variables.** O(n) time, O(1) space."],
            "treats '0' as decodable; counts '06'; exponential recursion.",
            "a correct DP with the zero rules.",
            "the O(1)-space DP with every zero case traced.",
            "Recursively take one or two digits: exponential without memoization.",
            "Bottom-up DP with two variables. O(n) time, O(1) space.",
            "A leading zero (0); '10' and '20'; '30' (0); long runs of 1s and 2s.",
            "a correct DP with help on zeros.",
            "the DP unaided with the zero cases.",
            "all of Mid quickly, plus the '*' wildcard variant.",
        ),
    },
    {
        "slug": "cb-maximum-product-subarray",
        "title": "Largest Subarray Product",
        "text": "Given a list of integers nums, return the largest product of any contiguous, non-empty subarray.",
        "signature": "maxProduct(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 2 * 10^4", "-10 <= nums[i] <= 10",
                        "The product of any subarray fits in a 32-bit integer"],
        "examples": [
            {"input": {"nums": [-2, 3, -4]}, "explanation": "All three multiply to 24, since the two negatives cancel."},
            {"input": {"nums": [0, -3]}, "explanation": "0 beats -3, and the pair also multiplies to 0."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                best = high = low = nums[0]
                for value in nums[1:]:
                    candidates = (value, high * value, low * value)
                    high, low = max(candidates), min(candidates)
                    best = max(best, high)
                return best
        """,
        "brute": """
            def solve(nums):
                best = None
                for i in range(len(nums)):
                    product = 1
                    for j in range(i, len(nums)):
                        product *= nums[j]
                        best = product if best is None else max(best, product)
                return best
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-4, 4) for _ in range(rng.randint(1, 8))]}
        """,
        "brief": make_brief(
            "cb-maximum-product-subarray", "Largest Subarray Product",
            "Can the candidate extend Kadane's idea by tracking both the largest and smallest product ending here, "
            "since a negative flips them.",
            ["**Tracks max and min products ending at each index.**",
             "**Explains why the min matters**: a negative value turns the smallest product into the largest.",
             "**Handles zeros** (they reset both).",
             "**States O(n) time and O(1) space.**"],
            "Kadane on products with only a max; skips negatives.",
            "the max/min tracking solution.",
            "the solution with the sign reasoning and zero handling traced.",
            "Every subarray's product: O(n^2).",
            "Track max and min products ending here. O(n) time, O(1) space.",
            "A single negative; zeros splitting the list; an odd number of negatives.",
            "the solution with a hint about negatives.",
            "max/min tracking unaided.",
            "all of Mid plus the prefix/suffix product alternative.",
        ),
    },
    {
        "slug": "cb-longest-increasing-subsequence",
        "title": "Longest Increasing Subsequence",
        "text": "Given a list of integers nums, return the length of its longest strictly increasing subsequence. A "
                "subsequence keeps the original order but may skip values.",
        "signature": "lengthOfLIS(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 2500", "-10^4 <= nums[i] <= 10^4"],
        "examples": [
            {"input": {"nums": [3, 1, 4, 1, 5, 9, 2, 6]}, "explanation": "3, 4, 5, 9 is one of the longest."},
            {"input": {"nums": [7, 7, 7]}, "explanation": "Equal values don't count as increasing."},
        ],
        "compare": "exact",
        "solve": """
            from bisect import bisect_left

            def solve(nums):
                tails = []
                for value in nums:
                    i = bisect_left(tails, value)
                    if i == len(tails):
                        tails.append(value)
                    else:
                        tails[i] = value
                return len(tails)
        """,
        "brute": """
            def solve(nums):
                best = [1] * len(nums)
                for i in range(len(nums)):
                    for j in range(i):
                        if nums[j] < nums[i]:
                            best[i] = max(best[i], best[j] + 1)
                return max(best)
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-5, 5) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-longest-increasing-subsequence", "Longest Increasing Subsequence",
            "Can the candidate give the O(n^2) DP and, for a strong answer, the O(n log n) patience-sorting idea.",
            ["**O(n^2) DP**: best[i] = 1 + max best[j] for j < i with nums[j] < nums[i].",
             "**O(n log n)**: keep the smallest tail of an increasing run of each length; binary search to "
             "replace.",
             "**Explains why the tails array works** (it isn't the subsequence itself).",
             "**Uses a strict comparison** (bisect_left) for strictly increasing."],
            "greedy longest run of increasing neighbors; non-strict comparison.",
            "the O(n^2) DP, correct.",
            "the O(n log n) tails solution with a correct explanation.",
            "Try every subsequence: O(2^n).",
            "Tails array with binary search. O(n log n) time, O(n) space.",
            "All equal; strictly decreasing; one element.",
            "the O(n^2) DP.",
            "the O(n^2) DP unaided and the O(n log n) idea with hints.",
            "the O(n log n) solution unaided, plus reconstructing the subsequence.",
        ),
    },
    {
        "slug": "cb-partition-equal-subset-sum",
        "title": "Split Into Two Equal Sums",
        "text": "Given a list of positive integers nums, return true if it can be split into two groups with equal sums, "
                "using every value in exactly one group, and false otherwise.",
        "signature": "canPartition(nums: list of integers) -> boolean",
        "constraints": ["1 <= nums.length <= 200", "1 <= nums[i] <= 100"],
        "examples": [
            {"input": {"nums": [3, 1, 1, 2, 2, 1]},
             "explanation": "The total is 10, and 3 + 2 makes 5, leaving 1 + 1 + 2 + 1 = 5."},
            {"input": {"nums": [1, 2, 5]}, "explanation": "The total is 8, but no group adds up to 4."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                total = sum(nums)
                if total % 2:
                    return False
                reachable = {0}
                for value in nums:
                    reachable |= {s + value for s in reachable if s + value <= total // 2}
                return total // 2 in reachable
        """,
        "brute": """
            from itertools import product

            def solve(nums):
                total = sum(nums)
                return any(2 * sum(v for v, c in zip(nums, choice) if c) == total
                           for choice in product((0, 1), repeat=len(nums)))
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(1, 9) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-partition-equal-subset-sum", "Split Into Two Equal Sums",
            "Can the candidate reduce to subset sum (reach half the total) and solve it with a 0/1 knapsack DP.",
            ["**Rejects odd totals** immediately.",
             "**Subset-sum DP to total / 2**: a boolean array updated from high to low per value (or a set).",
             "**Explains the reverse loop** (each value used at most once).",
             "**States O(n x total) time and O(total) space.**"],
            "greedy splitting; tries every subset without improvement.",
            "a correct subset-sum DP.",
            "the 1-D DP with the reverse-iteration reasoning (or a bitset).",
            "Try every subset: O(2^n).",
            "0/1 knapsack boolean DP up to total / 2. O(n x total) time, O(total) space.",
            "Odd total; one value; a single value equal to half the total.",
            "a DP with a hint.",
            "the subset-sum DP unaided.",
            "all of Mid plus the bitset trick.",
        ),
    },
]
