"""Batch 16: ten Medium dynamic-programming problems. See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-combination-sum-iv",
        "title": "Ordered Ways to Reach a Target",
        "text": "Given a list of different positive integers nums and a target, return how many sequences of values "
                "from nums (each value usable any number of times) add up to target. Sequences with the same values "
                "in a different order count as different.",
        "signature": "countSequences(nums: list of integers, target: integer) -> integer",
        "constraints": ["1 <= nums.length <= 200", "1 <= nums[i] <= 1000, all different", "1 <= target <= 1000",
                        "The answer fits in a 32-bit integer"],
        "examples": [
            {"input": {"nums": [1, 3], "target": 4}, "explanation": "1 + 1 + 1 + 1, 1 + 3 and 3 + 1 make three sequences."},
            {"input": {"nums": [5], "target": 3}, "explanation": "Nothing made of 5s adds up to 3."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, target):
                ways = [1] + [0] * target
                for total in range(1, target + 1):
                    for value in nums:
                        if value <= total:
                            ways[total] += ways[total - value]
                return ways[target]
        """,
        "brute": """
            def solve(nums, target):
                def count(remaining):
                    if remaining == 0:
                        return 1
                    return sum(count(remaining - v) for v in nums if v <= remaining)
                return count(target)
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': rng.sample(range(1, 6), rng.randint(1, 3)), 'target': rng.randint(1, 12)}
        """,
        "brief": make_brief(
            "cb-combination-sum-iv", "Ordered Ways to Reach a Target",
            "Can the candidate see that order matters, so the DP loops over totals outside and values inside "
            "(the opposite of counting combinations).",
            ["**dp[t] = sum of dp[t - v] over values v**, with dp[0] = 1.",
             "**Explains the loop order**: totals outside counts orderings; values outside would count "
             "combinations (Coin Change II).",
             "**States O(target x n) time.**",
             "**Mentions the negative-number follow-up** (infinite sequences without a length limit)."],
            "counts combinations instead of sequences; exponential recursion.",
            "a correct DP with complexity.",
            "the DP with the loop-order contrast explained.",
            "Recursively try every value as the next one: exponential.",
            "Bottom-up DP over totals. O(target x n) time, O(target) space.",
            "No sequence (0); target equal to a value; a value of 1.",
            "a memoized recursion.",
            "the bottom-up DP with the order explained.",
            "all of Mid plus the negative-values discussion.",
        ),
    },
    {
        "slug": "cb-perfect-squares",
        "title": "Fewest Square Numbers",
        "text": "Given a positive integer n, return the smallest number of perfect squares (1, 4, 9, 16, ...) that add "
                "up to n. A square may be used more than once.",
        "signature": "numSquares(n: integer) -> integer",
        "constraints": ["1 <= n <= 10^4"],
        "examples": [
            {"input": {"n": 13}, "explanation": "4 + 9 = 13 uses two squares."},
            {"input": {"n": 7}, "explanation": "7 needs four: 4 + 1 + 1 + 1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n):
                best = [0] + [n] * n
                for total in range(1, n + 1):
                    root = 1
                    while root * root <= total:
                        best[total] = min(best[total], best[total - root * root] + 1)
                        root += 1
                return best[n]
        """,
        "brute": """
            def solve(n):
                squares = [k * k for k in range(1, n + 1) if k * k <= n]
                level, frontier, seen = 0, {n}, {n}
                while True:
                    level += 1
                    next_frontier = set()
                    for remaining in frontier:
                        for square in squares:
                            if square == remaining:
                                return level
                            if square < remaining and remaining - square not in seen:
                                seen.add(remaining - square)
                                next_frontier.add(remaining - square)
                    frontier = next_frontier
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(1, 300)}
        """,
        "brief": make_brief(
            "cb-perfect-squares", "Fewest Square Numbers",
            "Can the candidate set up an unbounded 'fewest items' DP (like coin change with squares), or a BFS "
            "over remainders.",
            ["**dp[t] = 1 + min dp[t - s^2]** over squares up to t.",
             "**Or BFS** from n subtracting squares; the first time 0 is reached gives the answer.",
             "**States O(n sqrt n) time.**",
             "**Mentions Lagrange's four-square theorem** (the answer is at most 4) as a stretch."],
            "greedy largest square first (fails on 12: 9 + 1 + 1 + 1 versus 4 + 4 + 4).",
            "a correct DP or BFS with complexity.",
            "the DP with the greedy counterexample and the at-most-4 fact.",
            "BFS over remainders: O(n sqrt n).",
            "DP over totals with square steps. O(n sqrt n) time, O(n) space.",
            "Perfect squares (1); n = 12 (greedy fails); n = 7 (needs 4).",
            "a DP with a hint.",
            "the DP or BFS unaided.",
            "all of Mid plus the number-theory shortcut.",
        ),
    },
    {
        "slug": "cb-integer-break",
        "title": "Best Product of a Split Number",
        "text": "Split the integer n into a sum of at least two positive integers, and return the largest possible "
                "product of those integers.",
        "signature": "integerBreak(n: integer) -> integer",
        "constraints": ["2 <= n <= 58"],
        "examples": [
            {"input": {"n": 8}, "explanation": "3 + 3 + 2 gives 3 * 3 * 2 = 18."},
            {"input": {"n": 2}, "explanation": "The only split is 1 + 1, with product 1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(n):
                best = [0, 1] + [0] * (n - 1)
                for total in range(2, n + 1):
                    for part in range(1, total):
                        best[total] = max(best[total], part * max(total - part, best[total - part]))
                return best[n]
        """,
        "brute": """
            def solve(n):
                def best(remaining, must_split):
                    result = 0 if must_split else remaining
                    for part in range(1, remaining):
                        result = max(result, part * best(remaining - part, False))
                    return result
                return best(n, True)
        """,
        "random_input": """
            def random_input(rng):
                return {'n': rng.randint(2, 20)}
        """,
        "brief": make_brief(
            "cb-integer-break", "Best Product of a Split Number",
            "Can the candidate write the DP (choose a first part, keep or split the rest), and spot the math: use "
            "as many 3s as possible.",
            ["**DP**: best[t] = max over parts p of p x max(t - p, best[t - p]).",
             "**Handles 'at least two parts'** (best[t] vs keeping t whole).",
             "**Finds the 3s pattern** (with a 4 instead of 3 + 1) and explains why.",
             "**States O(n^2) for the DP, O(1) for the formula.**"],
            "always splits in half; forgets the at-least-two rule for small n.",
            "a correct DP.",
            "the DP plus the 3s argument.",
            "Recursively try every first part: exponential.",
            "DP over n (O(n^2)), or the closed form using 3s. O(1).",
            "n = 2 (1); n = 3 (2); n = 4 (4).",
            "a correct DP with help on the split rule.",
            "the DP unaided.",
            "the closed form with a proof sketch.",
        ),
    },
    {
        "slug": "cb-count-paths",
        "title": "Paths Through a Grid",
        "text": "A robot starts at the top-left corner of an m by n grid and moves only right or down, one cell at a "
                "time. Return the number of different paths to the bottom-right corner.",
        "signature": "uniquePaths(m: integer, n: integer) -> integer",
        "constraints": ["1 <= m, n <= 100", "The answer fits in a 32-bit integer"],
        "examples": [
            {"input": {"m": 3, "n": 3}, "explanation": "Any order of 2 rights and 2 downs works, and there are 6."},
            {"input": {"m": 1, "n": 5}, "explanation": "One row leaves only the path straight right."},
        ],
        "compare": "exact",
        "solve": """
            def solve(m, n):
                row = [1] * n
                for _ in range(1, m):
                    for c in range(1, n):
                        row[c] += row[c - 1]
                return row[-1]
        """,
        "brute": """
            from math import comb

            def solve(m, n):
                return comb(m + n - 2, m - 1)
        """,
        "random_input": """
            def random_input(rng):
                return {'m': rng.randint(1, 12), 'n': rng.randint(1, 12)}
        """,
        "brief": make_brief(
            "cb-count-paths", "Paths Through a Grid",
            "Can the candidate set up a grid DP (paths to a cell = paths from above + paths from the left), and "
            "see the combinatorial formula.",
            ["**dp[r][c] = dp[r-1][c] + dp[r][c-1]**, with the first row and column all 1.",
             "**Reduces to one row** of O(n) space.",
             "**Knows the formula** C(m + n - 2, m - 1) and why (choosing which moves are down).",
             "**States O(m x n) time.**"],
            "exponential recursion without memoization.",
            "a correct grid DP.",
            "the 1-row DP plus the combinatorial formula with its reasoning.",
            "Recursively count paths from each cell: exponential.",
            "One-row DP: O(m x n) time, O(n) space; or the binomial coefficient.",
            "A single row or column (1); a 1 by 1 grid (1).",
            "a correct DP.",
            "the 1-row DP unaided.",
            "all of Mid plus the formula.",
        ),
    },
    {
        "slug": "cb-unique-paths-ii",
        "title": "Paths Around Obstacles",
        "text": "grid has 0 for an open cell and 1 for an obstacle. A robot starts at the top-left cell and moves only "
                "right or down, never onto an obstacle. Return the number of different paths to the bottom-right "
                "cell, or 0 if there is none. In the pictures, # is an obstacle and . an open cell.",
        "signature": "pathsWithObstacles(grid: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 100", "grid[r][c] is 0 or 1", "The answer fits in a 32-bit integer"],
        "examples": [
            {"input": {"grid": [[0, 0, 0], [0, 0, 1], [0, 0, 0]]},
             "explanation": "Of the 6 paths across a 3 by 3 grid, the 3 that pass the obstacle are lost."},
            {"input": {"grid": [[1]]}, "explanation": "The starting cell itself is an obstacle."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(grid):
                return '\\n'.join(' '.join('#' if cell else '.' for cell in row) for row in grid)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(grid):
                columns = len(grid[0])
                row = [0] * columns
                row[0] = 1
                for r in range(len(grid)):
                    for c in range(columns):
                        if grid[r][c]:
                            row[c] = 0
                        elif c > 0:
                            row[c] += row[c - 1]
                return row[-1]
        """,
        "brute": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                def walk(r, c):
                    if r >= rows or c >= columns or grid[r][c]:
                        return 0
                    if (r, c) == (rows - 1, columns - 1):
                        return 1
                    return walk(r + 1, c) + walk(r, c + 1)
                return walk(0, 0)
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'grid': [[1 if rng.random() < 0.2 else 0 for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-unique-paths-ii", "Paths Around Obstacles",
            "Can the candidate add obstacles to the grid-paths DP, setting blocked cells to 0 and handling the "
            "first row and column.",
            ["**Blocked cells contribute 0**; open cells sum from above and left.",
             "**Initializes correctly**: an obstacle in the first row or column blocks everything after it.",
             "**Handles a blocked start or end** (0).",
             "**One-row DP**, O(rows x columns) time, O(columns) space."],
            "initializes the first row and column to 1 regardless of obstacles.",
            "a correct grid DP with obstacles.",
            "the 1-row DP with the start, end and first-row cases traced.",
            "Recursively count paths: exponential.",
            "One-row DP zeroing blocked cells. O(rows x columns).",
            "Blocked start or end; an obstacle early in the first row; a fully open grid.",
            "a correct DP with help on initialization.",
            "the DP unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-minimum-path-sum",
        "title": "Cheapest Path Through a Grid",
        "text": "grid holds non-negative numbers. Moving only right or down from the top-left cell to the bottom-right "
                "cell, return the smallest possible sum of the numbers on the path, including both corners.",
        "signature": "minPathSum(grid: list of lists of integers) -> integer",
        "constraints": ["1 <= rows, columns <= 200", "0 <= grid[r][c] <= 200"],
        "examples": [
            {"input": {"grid": [[2, 1, 4], [3, 1, 1], [5, 2, 1]]},
             "explanation": "Right, down, right, down passes 2, 1, 1, 1, 1 for a sum of 6."},
            {"input": {"grid": [[1, 2], [3, 4]]}, "explanation": "Right then down gives 1 + 2 + 4 = 7."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(grid):
                return draw_grid(grid)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(grid):
                columns = len(grid[0])
                row = [0] * columns
                for r, values in enumerate(grid):
                    for c, value in enumerate(values):
                        if r == 0 and c == 0:
                            row[c] = value
                        elif r == 0:
                            row[c] = row[c - 1] + value
                        elif c == 0:
                            row[c] = row[c] + value
                        else:
                            row[c] = min(row[c], row[c - 1]) + value
                return row[-1]
        """,
        "brute": """
            def solve(grid):
                rows, columns = len(grid), len(grid[0])
                def walk(r, c):
                    if (r, c) == (rows - 1, columns - 1):
                        return grid[r][c]
                    options = []
                    if r + 1 < rows:
                        options.append(walk(r + 1, c))
                    if c + 1 < columns:
                        options.append(walk(r, c + 1))
                    return grid[r][c] + min(options)
                return walk(0, 0)
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 4), rng.randint(1, 4)
                return {'grid': [[rng.randint(0, 9) for _ in range(columns)] for _ in range(rows)]}
        """,
        "brief": make_brief(
            "cb-minimum-path-sum", "Cheapest Path Through a Grid",
            "Can the candidate write the grid DP for a minimum (cell value + min of above and left) with correct "
            "edges.",
            ["**dp[r][c] = grid[r][c] + min(dp[r-1][c], dp[r][c-1])**, with the first row and column as running "
             "sums.",
             "**Reduces to one row** or updates the grid in place (if allowed).",
             "**States O(rows x columns) time.**"],
            "greedy cheapest next step; ignores the edge rows.",
            "a correct grid DP.",
            "the 1-row DP with edges handled.",
            "Recursively try both moves from every cell: exponential.",
            "Grid DP in one row. O(rows x columns) time, O(columns) space.",
            "One row or column; zeros; a single cell.",
            "a correct DP.",
            "the DP unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-last-stone-weight-ii",
        "title": "Smallest Final Stone",
        "text": "You are given the weights of some stones. Repeatedly choose any two stones and smash them together: if "
                "they weigh the same, both are destroyed; otherwise the lighter is destroyed and the heavier loses the "
                "lighter one's weight. Continue until at most one stone is left. Return the smallest possible weight of "
                "the last stone, or 0 if none is left.",
        "signature": "lastStoneWeightII(stones: list of integers) -> integer",
        "constraints": ["1 <= stones.length <= 30", "1 <= stones[i] <= 100"],
        "examples": [
            {"input": {"stones": [3, 1, 4]},
             "explanation": "Smash 1 into 4 to leave 3, then smash the two 3s together, leaving nothing."},
            {"input": {"stones": [5, 9]}, "explanation": "The only smash leaves a stone of 9 - 5 = 4."},
        ],
        "compare": "exact",
        "solve": """
            def solve(stones):
                total = sum(stones)
                reachable = {0}
                for stone in stones:
                    reachable |= {s + stone for s in reachable if s + stone <= total // 2}
                return total - 2 * max(reachable)
        """,
        "brute": """
            from functools import lru_cache

            def solve(stones):
                @lru_cache(maxsize=None)
                def best(state):
                    if len(state) <= 1:
                        return state[0] if state else 0
                    result = None
                    for i in range(len(state)):
                        for j in range(i + 1, len(state)):
                            rest = list(state[:i] + state[i + 1:j] + state[j + 1:])
                            if state[i] != state[j]:
                                rest.append(abs(state[i] - state[j]))
                            value = best(tuple(sorted(rest)))
                            result = value if result is None else min(result, value)
                    return result
                return best(tuple(sorted(stones)))
        """,
        "random_input": """
            def random_input(rng):
                return {'stones': [rng.randint(1, 9) for _ in range(rng.randint(1, 6))]}
        """,
        "brief": make_brief(
            "cb-last-stone-weight-ii", "Smallest Final Stone",
            "Can the candidate see that any smash sequence splits the stones into two signed groups, reducing the "
            "problem to the most balanced partition (subset sum).",
            ["**Reframes**: the final weight is |sum(A) - sum(B)| for some split of the stones into two groups.",
             "**Subset-sum DP** for the largest sum not exceeding total / 2.",
             "**States O(n x total) time.**",
             "**Contrasts with Last Stone Weight**, where the heaviest-first rule is fixed."],
            "greedily smashes the heaviest pair; tries every sequence.",
            "the subset-sum reduction with a correct DP.",
            "the reduction explained (why any split is achievable) plus the DP.",
            "Search every sequence of smashes: exponential.",
            "Subset-sum DP up to total / 2; answer total - 2 x best. O(n x total).",
            "One stone; two equal stones (0); all equal stones.",
            "the reduction with heavy hints.",
            "the reduction and DP with a hint.",
            "the reduction unaided with its justification.",
        ),
    },
    {
        "slug": "cb-buy-and-sell-crypto-with-cooldown",
        "title": "Trading With a Cooldown",
        "text": "prices[i] is a stock's price on day i. You may make as many trades as you like, holding at most one "
                "share at a time, but after you sell you must wait one day before buying again (no buying the next "
                "day). Return the largest total profit.",
        "signature": "maxProfitCooldown(prices: list of integers) -> integer",
        "constraints": ["1 <= prices.length <= 5000", "0 <= prices[i] <= 1000"],
        "examples": [
            {"input": {"prices": [2, 4, 1, 7]},
             "explanation": "Buying at 1 and selling at 7 earns 6; selling at 4 first would block buying the next "
                            "day at 1."},
            {"input": {"prices": [5]}, "explanation": "One day allows no trade."},
        ],
        "compare": "exact",
        "solve": """
            def solve(prices):
                holding, sold, resting = float('-inf'), 0, 0
                for price in prices:
                    holding, sold, resting = max(holding, resting - price), holding + price, max(resting, sold)
                return max(sold, resting)
        """,
        "brute": """
            from functools import lru_cache

            def solve(prices):
                @lru_cache(maxsize=None)
                def best(day, holding):
                    if day >= len(prices):
                        return 0
                    stay = best(day + 1, holding)
                    if holding:
                        return max(stay, prices[day] + best(day + 2, False))
                    return max(stay, -prices[day] + best(day + 1, True))
                return best(0, False)
        """,
        "random_input": """
            def random_input(rng):
                return {'prices': [rng.randint(0, 9) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-buy-and-sell-crypto-with-cooldown", "Trading With a Cooldown",
            "Can the candidate model trading as a small state machine (holding, just sold, resting) and write its "
            "DP transitions.",
            ["**Defines states**: holding a share, sold today, resting (free to buy).",
             "**Transitions**: buy only from resting; selling moves to sold; sold moves to resting next day.",
             "**Compresses to three variables.** O(n) time, O(1) space.",
             "**Or memoizes (day, holding)** with a two-day jump after selling."],
            "the unlimited-trades greedy, ignoring the cooldown.",
            "a correct state DP or memoized recursion.",
            "the three-state machine explained and compressed.",
            "Memoized recursion over (day, holding). O(n).",
            "Three-state DP. O(n) time, O(1) space.",
            "One day; falling prices; a dip right after a sale.",
            "a memoized recursion with help.",
            "the state DP unaided.",
            "all of Mid plus the fee and k-transaction variants.",
        ),
    },
    {
        "slug": "cb-coin-change-ii",
        "title": "Ways to Make an Amount",
        "text": "Given coin values and an amount, return the number of different combinations of coins that add up to "
                "the amount, using as many coins of each value as you like. Combinations are counted regardless of "
                "order (1 + 2 and 2 + 1 are the same). An amount of 0 has exactly one combination: no coins.",
        "signature": "countCombinations(amount: integer, coins: list of integers) -> integer",
        "constraints": ["0 <= amount <= 5000", "1 <= coins.length <= 300", "1 <= coins[i] <= 5000, all different",
                        "The answer fits in a 32-bit integer"],
        "examples": [
            {"input": {"amount": 4, "coins": [1, 2]}, "explanation": "1 + 1 + 1 + 1, 1 + 1 + 2 and 2 + 2."},
            {"input": {"amount": 3, "coins": [2]}, "explanation": "Coins of 2 can't make an odd amount."},
        ],
        "compare": "exact",
        "solve": """
            def solve(amount, coins):
                ways = [1] + [0] * amount
                for coin in coins:
                    for total in range(coin, amount + 1):
                        ways[total] += ways[total - coin]
                return ways[amount]
        """,
        "brute": """
            def solve(amount, coins):
                def count(i, remaining):
                    if remaining == 0:
                        return 1
                    if i == len(coins):
                        return 0
                    total, k = 0, 0
                    while k * coins[i] <= remaining:
                        total += count(i + 1, remaining - k * coins[i])
                        k += 1
                    return total
                return count(0, amount)
        """,
        "random_input": """
            def random_input(rng):
                return {'amount': rng.randint(0, 15), 'coins': rng.sample(range(1, 8), rng.randint(1, 3))}
        """,
        "brief": make_brief(
            "cb-coin-change-ii", "Ways to Make an Amount",
            "Can the candidate count combinations (not orderings) by looping over coins outside and amounts inside.",
            ["**dp[a] += dp[a - coin]**, iterating coins in the outer loop.",
             "**Explains why the loop order prevents counting orderings** twice.",
             "**dp[0] = 1.** O(amount x coins) time, O(amount) space."],
            "loops amounts outside (counts orderings); misses amount 0.",
            "a correct combination DP.",
            "the DP with the loop-order reasoning contrasted with Combination Sum IV.",
            "Recursively choose how many of each coin: exponential.",
            "1-D DP with coins in the outer loop. O(amount x coins).",
            "Amount 0 (1); unreachable amounts (0); a single coin.",
            "a memoized recursion.",
            "the 1-D DP with the loop order explained.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-target-sum",
        "title": "Signs That Reach a Target",
        "text": "Given a list of integers nums and a target, put a plus or a minus sign before every value and add them "
                "up. Return how many ways of choosing the signs give exactly target. A 0 can take either sign, and "
                "the two choices count as different ways.",
        "signature": "findTargetSumWays(nums: list of integers, target: integer) -> integer",
        "constraints": ["1 <= nums.length <= 20", "0 <= nums[i] <= 1000", "-1000 <= target <= 1000"],
        "examples": [
            {"input": {"nums": [1, 2, 1], "target": 2}, "explanation": "+1 + 2 - 1 and -1 + 2 + 1 both make 2."},
            {"input": {"nums": [4], "target": 4}, "explanation": "Only +4 works."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, target):
                counts = {0: 1}
                for value in nums:
                    updated = {}
                    for total, ways in counts.items():
                        updated[total + value] = updated.get(total + value, 0) + ways
                        updated[total - value] = updated.get(total - value, 0) + ways
                    counts = updated
                return counts.get(target, 0)
        """,
        "brute": """
            from itertools import product

            def solve(nums, target):
                return sum(1 for signs in product((1, -1), repeat=len(nums))
                           if sum(s * v for s, v in zip(signs, nums)) == target)
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 4) for _ in range(rng.randint(1, 8))], 'target': rng.randint(-5, 5)}
        """,
        "brief": make_brief(
            "cb-target-sum", "Signs That Reach a Target",
            "Can the candidate count sign assignments with a DP over reachable sums, or reduce to subset sum.",
            ["**DP over sums**: a map from running total to number of ways, updated per value.",
             "**Or reduces**: the plus group must sum to (total + target) / 2, then count subsets.",
             "**Handles zeros** (each doubles the count) and impossible parity.",
             "**States O(n x total) time.**"],
            "tries every assignment (2^n) without improvement; mishandles zeros.",
            "a correct DP over sums.",
            "the subset-count reduction with the parity check and zeros handled.",
            "Try every sign assignment: O(2^n).",
            "Count subsets summing to (total + target) / 2. O(n x total).",
            "Zeros in nums; a target larger than the total (0); odd (total + target).",
            "memoized recursion.",
            "the DP over sums unaided.",
            "the subset-sum reduction with its edge cases.",
        ),
    },
]
