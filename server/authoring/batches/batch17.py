"""Batch 17: ten Medium problems (2-D DP, game DP, greedy). See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-interleaving-string",
        "title": "Interleave Two Strings",
        "text": "Given strings s1, s2 and s3, return true if s3 can be formed by interleaving s1 and s2: using every "
                "character of both exactly once, keeping each string's characters in their original order. Otherwise "
                "return false.",
        "signature": "isInterleave(s1: string, s2: string, s3: string) -> boolean",
        "constraints": ["0 <= s1.length, s2.length <= 100", "0 <= s3.length <= 200",
                        "All three contain only lowercase English letters"],
        "examples": [
            {"input": {"s1": "ab", "s2": "cd", "s3": "acbd"},
             "explanation": "Take a, then c, then b, then d: each string's letters stay in order."},
            {"input": {"s1": "ab", "s2": "cd", "s3": "adbc"},
             "explanation": "d appears before c, but c comes first in s2."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s1, s2, s3):
                if len(s1) + len(s2) != len(s3):
                    return False
                row = [False] * (len(s2) + 1)
                for i in range(len(s1) + 1):
                    for j in range(len(s2) + 1):
                        if i == 0 and j == 0:
                            row[j] = True
                        else:
                            from_s1 = i > 0 and row[j] and s1[i - 1] == s3[i + j - 1]
                            from_s2 = j > 0 and row[j - 1] and s2[j - 1] == s3[i + j - 1]
                            row[j] = from_s1 or from_s2
                return row[len(s2)]
        """,
        "brute": """
            def solve(s1, s2, s3):
                def go(i, j):
                    if i + j == len(s3):
                        return i == len(s1) and j == len(s2)
                    if i < len(s1) and s1[i] == s3[i + j] and go(i + 1, j):
                        return True
                    return j < len(s2) and s2[j] == s3[i + j] and go(i, j + 1)
                return len(s1) + len(s2) == len(s3) and go(0, 0)
        """,
        "random_input": """
            def random_input(rng):
                s1 = ''.join(rng.choice('ab') for _ in range(rng.randint(0, 4)))
                s2 = ''.join(rng.choice('ab') for _ in range(rng.randint(0, 4)))
                letters = [(c, 1) for c in s1] + [(c, 2) for c in s2]
                if rng.random() < 0.6:
                    a, b, s3 = list(s1), list(s2), ''
                    while a or b:
                        if a and (not b or rng.random() < 0.5):
                            s3 += a.pop(0)
                        else:
                            s3 += b.pop(0)
                else:
                    s3 = ''.join(rng.choice('ab') for _ in range(len(s1) + len(s2) + rng.choice((0, 0, 1))))
                return {'s1': s1, 's2': s2, 's3': s3}
        """,
        "brief": make_brief(
            "cb-interleaving-string", "Interleave Two Strings",
            "Can the candidate see that greedy matching fails and set up a 2-D DP over how much of each string has "
            "been used.",
            ["**dp[i][j]: the first i of s1 and j of s2 form the first i + j of s3.**",
             "**Transition**: from dp[i-1][j] if s1[i-1] matches, or dp[i][j-1] if s2[j-1] matches.",
             "**Checks the lengths first.** Reduces to one row. O(m x n) time.",
             "**Shows why greedy fails** when both strings could supply the next letter."],
            "greedy matching; uses a set of letters; ignores the length check.",
            "a correct memoized recursion or 2-D DP.",
            "the 1-row DP with the greedy counterexample.",
            "Recursively take the next letter from either string: exponential.",
            "2-D DP over (i, j), in one row. O(m x n) time, O(n) space.",
            "Empty strings; length mismatch; both strings offering the same letter.",
            "memoized recursion with help.",
            "the DP unaided.",
            "all of Mid plus the space reduction.",
        ),
    },
    {
        "slug": "cb-stone-game",
        "title": "Taking Piles From Either End",
        "text": "An even number of piles of stones stand in a row, piles[i] stones in pile i, and the total is odd. Alice "
                "and Bob take turns, Alice first; on each turn a player takes a whole pile from either end of the row. "
                "When no piles remain, the player with more stones wins. Assuming both play as well as possible, "
                "return true if Alice wins.",
        "signature": "aliceWins(piles: list of integers) -> boolean",
        "constraints": ["2 <= piles.length <= 500, and piles.length is even", "1 <= piles[i] <= 500",
                        "The total number of stones is odd"],
        "examples": [
            {"input": {"piles": [3, 7, 2, 3]}, "explanation": "With best play Alice ends with more of the 15 stones."},
            {"input": {"piles": [2, 1]}, "explanation": "Alice takes the 2, leaving Bob the 1."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(piles):
                return '' if len(piles) % 2 == 0 and sum(piles) % 2 == 1 else 'needs an even pile count and an odd total'
        """,
        "solve": """
            def solve(piles):
                n = len(piles)
                lead = list(piles)  # lead[i]: best score difference for the player to move on piles[i..j]
                for length in range(2, n + 1):
                    for i in range(n - length + 1):
                        j = i + length - 1
                        lead[i] = max(piles[i] - lead[i + 1], piles[j] - lead[i])
                return lead[0] > 0
        """,
        "brute": """
            from functools import lru_cache

            def solve(piles):
                @lru_cache(maxsize=None)
                def best(i, j):
                    if i > j:
                        return 0
                    return max(piles[i] - best(i + 1, j), piles[j] - best(i, j - 1))
                return best(0, len(piles) - 1) > 0
        """,
        "random_input": """
            def random_input(rng):
                n = rng.choice((2, 4, 6))
                piles = [rng.randint(1, 9) for _ in range(n)]
                if sum(piles) % 2 == 0:
                    piles[0] += 1
                return {'piles': piles}
        """,
        "brief": make_brief(
            "cb-stone-game", "Taking Piles From Either End",
            "Can the candidate model a two-player optimal game with a DP on the score difference, and notice the "
            "math shortcut for this version.",
            ["**DP on intervals**: best difference = max(take left - best(rest), take right - best(rest)).",
             "**Explains minimax via differences** (the opponent's best is subtracted).",
             "**Spots the shortcut**: with an even count, Alice can take all even-index or all odd-index piles, "
             "and the totals differ, so she always wins.",
             "**States O(n^2) for the DP, O(1) for the shortcut.**"],
            "greedy take-the-larger-end; simulates only one line of play.",
            "a correct interval DP.",
            "the DP plus the parity argument for the shortcut.",
            "Minimax recursion with memoization over (i, j): O(n^2).",
            "Interval DP on score difference (O(n^2)), or return true by the parity argument.",
            "Two piles; equal-looking ends; large values in the middle.",
            "a memoized minimax with help.",
            "the interval DP unaided.",
            "all of Mid plus the parity proof.",
        ),
    },
    {
        "slug": "cb-stone-game-ii",
        "title": "Taking Piles With a Growing Limit",
        "text": "Piles of stones stand in a row, piles[i] stones in pile i. Alice and Bob take turns, Alice first, with a "
                "number M that starts at 1. On a turn, the player takes all the stones in the first X remaining piles, "
                "for some X with 1 <= X <= 2M, and then M becomes max(M, X). The game ends when no piles remain. "
                "Assuming both play to collect as many stones as possible, return how many stones Alice gets.",
        "signature": "aliceStones(piles: list of integers) -> integer",
        "constraints": ["1 <= piles.length <= 100", "1 <= piles[i] <= 10^4"],
        "examples": [
            {"input": {"piles": [1, 2, 3]},
             "explanation": "Taking the first two piles gives Alice 3, and Bob takes the last 3; taking only the first "
                            "would let Bob take 2 + 3."},
            {"input": {"piles": [5]}, "explanation": "Alice takes the only pile."},
        ],
        "compare": "exact",
        "solve": """
            from functools import lru_cache

            def solve(piles):
                n = len(piles)
                suffix = [0] * (n + 1)
                for i in range(n - 1, -1, -1):
                    suffix[i] = suffix[i + 1] + piles[i]

                @lru_cache(maxsize=None)
                def best(i, m):
                    if i + 2 * m >= n:
                        return suffix[i]
                    return max(suffix[i] - best(i + x, max(m, x)) for x in range(1, 2 * m + 1))
                return best(0, 1)
        """,
        "brute": """
            def solve(piles):
                n = len(piles)
                def play(i, m, alice_turn):
                    # returns (alice, bob) stones from position i on, each player maximizing their own total
                    if i >= n:
                        return (0, 0)
                    options = []
                    for x in range(1, 2 * m + 1):
                        if i + x > n:
                            break
                        taken = sum(piles[i:i + x])
                        alice, bob = play(i + x, max(m, x), not alice_turn)
                        options.append((alice + taken, bob) if alice_turn else (alice, bob + taken))
                    return max(options, key=lambda pair: pair[0] if alice_turn else pair[1])
                return play(0, 1, True)[0]
        """,
        "random_input": """
            def random_input(rng):
                return {'piles': [rng.randint(1, 9) for _ in range(rng.randint(1, 7))]}
        """,
        "brief": make_brief(
            "cb-stone-game-ii", "Taking Piles With a Growing Limit",
            "Can the candidate define a game DP over (position, M) using suffix sums, where the mover's best is "
            "everything left minus the opponent's best.",
            ["**State (i, M)**: the most stones the player to move can get from pile i on.",
             "**Uses suffix sums**: best(i, M) = max over X of suffix[i] - best(i + X, max(M, X)).",
             "**Base case**: if 2M covers the rest, take it all.",
             "**States O(n^3) time** (n^2 states, n choices)."],
            "greedy largest X; forgets to update M; simulates without memoization.",
            "a correct memoized game DP.",
            "the suffix-sum formulation with the base case explained.",
            "Recursive minimax without memoization: exponential.",
            "Memoized DP over (i, M) with suffix sums. O(n^3).",
            "One pile; 2M covering everything; all equal piles.",
            "a memoized DP with heavy guidance.",
            "the DP with hints on the state.",
            "the suffix-sum DP unaided.",
        ),
    },
    {
        "slug": "cb-edit-distance",
        "title": "Edit Distance",
        "text": "Given strings word1 and word2, return the smallest number of operations that turn word1 into word2. "
                "Each operation inserts one character, deletes one character, or replaces one character with another.",
        "signature": "minDistance(word1: string, word2: string) -> integer",
        "constraints": ["0 <= word1.length, word2.length <= 500",
                        "Both contain only lowercase English letters"],
        "examples": [
            {"input": {"word1": "kitten", "word2": "sitting"},
             "explanation": "Replace k with s, replace e with i, and insert g at the end."},
            {"input": {"word1": "abc", "word2": ""}, "explanation": "All three letters must be deleted."},
        ],
        "compare": "exact",
        "solve": """
            def solve(word1, word2):
                previous = list(range(len(word2) + 1))
                for i in range(1, len(word1) + 1):
                    current = [i] + [0] * len(word2)
                    for j in range(1, len(word2) + 1):
                        if word1[i - 1] == word2[j - 1]:
                            current[j] = previous[j - 1]
                        else:
                            current[j] = 1 + min(previous[j], current[j - 1], previous[j - 1])
                    previous = current
                return previous[-1]
        """,
        "brute": """
            def solve(word1, word2):
                # breadth-first over edited strings, keeping only prefixes that can still matter
                letters = set(word2) | {'a'}
                frontier, seen, steps = {word1}, {word1}, 0
                while word2 not in frontier:
                    steps += 1
                    nxt = set()
                    for w in frontier:
                        candidates = {w[:i] + w[i + 1:] for i in range(len(w))}
                        candidates |= {w[:i] + c + w[i:] for i in range(len(w) + 1) for c in letters}
                        candidates |= {w[:i] + c + w[i + 1:] for i in range(len(w)) for c in letters}
                        for candidate in candidates:
                            if candidate not in seen and len(candidate) <= len(word2) + len(word1):
                                seen.add(candidate)
                                nxt.add(candidate)
                    frontier = nxt
                return steps
        """,
        "random_input": """
            def random_input(rng):
                return {'word1': ''.join(rng.choice('ab') for _ in range(rng.randint(0, 3))),
                        'word2': ''.join(rng.choice('ab') for _ in range(rng.randint(0, 3)))}
        """,
        "brief": make_brief(
            "cb-edit-distance", "Edit Distance",
            "Can the candidate derive the classic 2-D DP from the three operations and explain each transition.",
            ["**dp[i][j] = cost to turn word1[:i] into word2[:j]**, with dp[i][0] = i and dp[0][j] = j.",
             "**Transitions**: equal letters copy dp[i-1][j-1]; otherwise 1 + min(delete, insert, replace).",
             "**Maps each neighbor to an operation** correctly.",
             "**Reduces to two rows.** O(m x n) time, O(n) space."],
            "counts differing positions; uses LCS without adjusting for replacements.",
            "a correct 2-D DP with complexity.",
            "the DP with each transition explained and the space reduction.",
            "Explore edits breadth-first: exponential.",
            "2-D DP in two rows. O(m x n) time, O(n) space.",
            "Empty strings; identical strings (0); completely different strings.",
            "a correct DP with help on transitions.",
            "the DP unaided.",
            "all of Mid plus reconstructing the operations.",
        ),
    },
    {
        "slug": "cb-maximum-sum-circular-subarray",
        "title": "Largest Sum in a Circular List",
        "text": "nums is circular: the last element is followed by the first. Return the largest sum of a non-empty "
                "contiguous subarray, which may wrap around the end, but may use each element at most once.",
        "signature": "maxCircularSum(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 3 * 10^4", "-3 * 10^4 <= nums[i] <= 3 * 10^4"],
        "examples": [
            {"input": {"nums": [4, -6, 1, 3]}, "explanation": "Wrapping around, 1 + 3 + 4 = 8."},
            {"input": {"nums": [-3, -2]}, "explanation": "Every value is negative, so the best is -2 alone."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                best_max = current_max = best_min = current_min = nums[0]
                for value in nums[1:]:
                    current_max = max(value, current_max + value)
                    best_max = max(best_max, current_max)
                    current_min = min(value, current_min + value)
                    best_min = min(best_min, current_min)
                total = sum(nums)
                if best_max < 0:
                    return best_max
                return max(best_max, total - best_min)
        """,
        "brute": """
            def solve(nums):
                n = len(nums)
                return max(sum(nums[(start + k) % n] for k in range(length))
                           for start in range(n) for length in range(1, n + 1))
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-6, 6) for _ in range(rng.randint(1, 8))]}
        """,
        "brief": make_brief(
            "cb-maximum-sum-circular-subarray", "Largest Sum in a Circular List",
            "Can the candidate see that a wrapping subarray is the total minus a non-wrapping minimum subarray, and "
            "handle the all-negative case.",
            ["**Runs Kadane for the maximum and for the minimum.**",
             "**Answer = max(best max, total - best min).**",
             "**Handles all-negative input** (total - min would be the empty subarray).",
             "**States O(n) time and O(1) space.**"],
            "plain Kadane ignoring wraparound; doubling the array without limiting length.",
            "a correct solution, maybe O(n^2) or with a deque on a doubled array.",
            "the max/min Kadane trick with the all-negative case explained.",
            "Try every start and length around the circle: O(n^2).",
            "Kadane for max and min sums; combine with the total. O(n) time, O(1) space.",
            "All negative; all positive (the whole circle); a single element.",
            "a correct but slower solution.",
            "the max/min trick with a hint.",
            "the trick unaided with the edge case.",
        ),
    },
    {
        "slug": "cb-longest-turbulent-subarray",
        "title": "Longest Zigzag Subarray",
        "text": "A subarray is turbulent if the comparison between each pair of neighbors alternates: up, down, up, ... or "
                "down, up, down, ..., with no two neighbors equal. A single element is turbulent. Given nums, return "
                "the length of its longest turbulent subarray.",
        "signature": "maxTurbulence(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 4 * 10^4", "0 <= nums[i] <= 10^9"],
        "examples": [
            {"input": {"nums": [1, 3, 2, 4, 4, 5]},
             "explanation": "1 < 3 > 2 < 4 alternates for 4 values; the equal 4s break it."},
            {"input": {"nums": [6, 6]}, "explanation": "Equal neighbors aren't turbulent, so the best is 1."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                best = up = down = 1
                for i in range(1, len(nums)):
                    if nums[i] > nums[i - 1]:
                        up, down = down + 1, 1
                    elif nums[i] < nums[i - 1]:
                        up, down = 1, up + 1
                    else:
                        up = down = 1
                    best = max(best, up, down)
                return best
        """,
        "brute": """
            def solve(nums):
                def turbulent(piece):
                    signs = [(b > a) - (b < a) for a, b in zip(piece, piece[1:])]
                    return all(s != 0 for s in signs) and all(x != y for x, y in zip(signs, signs[1:]))
                return max(j - i for i in range(len(nums)) for j in range(i + 1, len(nums) + 1)
                           if turbulent(nums[i:j]))
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 4) for _ in range(rng.randint(1, 9))]}
        """,
        "brief": make_brief(
            "cb-longest-turbulent-subarray", "Longest Zigzag Subarray",
            "Can the candidate track the longest run ending here in each direction, or slide a window that resets "
            "on a failed alternation.",
            ["**Keeps two lengths**: longest turbulent run ending here with an up step, and with a down step.",
             "**Resets on equal neighbors.**",
             "**Or slides a window**, restarting where the alternation breaks.",
             "**States O(n) time and O(1) space.**"],
            "counts sign changes globally; treats equal neighbors as valid.",
            "a correct sliding window or two-length DP.",
            "the DP with resets on equals, traced on an example.",
            "Check every subarray: O(n^2) to O(n^3).",
            "Two running lengths (up and down). O(n) time, O(1) space.",
            "All equal (1); a single element; strictly increasing (2).",
            "a correct solution with help.",
            "the O(n) solution unaided.",
            "all of Mid quickly.",
        ),
    },
    {
        "slug": "cb-jump-game-ii",
        "title": "Fewest Jumps to the End",
        "text": "You start at index 0 of a list nums. From index i you may jump forward any number of positions from 1 up "
                "to nums[i]. The last index can always be reached. Return the fewest jumps needed to reach it.",
        "signature": "minJumps(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 10^4", "0 <= nums[i] <= 1000", "The last index is reachable"],
        "examples": [
            {"input": {"nums": [1, 2, 1, 1, 1]},
             "explanation": "Jump to index 1, then 2 ahead to index 3, then to the last index: 3 jumps."},
            {"input": {"nums": [0]}, "explanation": "You already stand on the last index."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(nums):
                farthest = 0
                for i, jump in enumerate(nums):
                    if i > farthest:
                        return 'the last index is not reachable'
                    farthest = max(farthest, i + jump)
                return ''
        """,
        "solve": """
            def solve(nums):
                jumps = current_end = farthest = 0
                for i in range(len(nums) - 1):
                    farthest = max(farthest, i + nums[i])
                    if i == current_end:
                        jumps += 1
                        current_end = farthest
                return jumps
        """,
        "brute": """
            def solve(nums):
                n = len(nums)
                fewest = [0] + [None] * (n - 1)
                for i in range(n):
                    if fewest[i] is None:
                        continue
                    for step in range(1, nums[i] + 1):
                        if i + step < n and (fewest[i + step] is None or fewest[i] + 1 < fewest[i + step]):
                            fewest[i + step] = fewest[i] + 1
                return fewest[-1]
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    nums = [rng.randint(0, 3) for _ in range(rng.randint(1, 9))]
                    farthest, ok = 0, True
                    for i, jump in enumerate(nums):
                        if i > farthest:
                            ok = False
                            break
                        farthest = max(farthest, i + jump)
                    if ok:
                        return {'nums': nums}
        """,
        "brief": make_brief(
            "cb-jump-game-ii", "Fewest Jumps to the End",
            "Can the candidate do greedy BFS by ranges: each jump extends the reachable range as far as possible.",
            ["**Tracks the current range end and the farthest reach**, adding a jump when the range end is passed.",
             "**Explains it as BFS levels** over index ranges.",
             "**Stops before the last index** (no extra jump).",
             "**States O(n) time, O(1) space.**"],
            "always jumps the maximum from the current index; O(n^2) DP without improvement.",
            "a correct DP or the greedy.",
            "the greedy with the BFS-level explanation.",
            "DP or BFS over indices: O(n^2).",
            "Greedy range expansion. O(n) time, O(1) space.",
            "A single element (0); exact reaches; large jumps early.",
            "the O(n^2) DP.",
            "the greedy with a hint.",
            "the greedy unaided with its argument.",
        ),
    },
    {
        "slug": "cb-jump-game-vii",
        "title": "Jumping Along Safe Spots",
        "text": "s is a string of 0s and 1s with s[0] = '0'. From index i you may jump to any index j with i + minJump <= j "
                "<= min(i + maxJump, s.length - 1), but only if s[j] = '0'. Starting at index 0, return true if you can "
                "reach the last index, and false otherwise.",
        "signature": "canReach(s: string, minJump: integer, maxJump: integer) -> boolean",
        "constraints": ["2 <= s.length <= 10^5", "s contains only '0' and '1', and s[0] == '0'",
                        "1 <= minJump <= maxJump < s.length"],
        "examples": [
            {"input": {"s": "0010", "minJump": 1, "maxJump": 2},
             "explanation": "0 to 1 to 3 lands only on 0s."},
            {"input": {"s": "0011010", "minJump": 2, "maxJump": 3},
             "explanation": "The only landings from index 0 are 2 and 3, and both are 1s."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(s, minJump, maxJump):
                return '' if s[0] == '0' and 1 <= minJump <= maxJump < len(s) else 'bad input'
        """,
        "solve": """
            def solve(s, minJump, maxJump):
                n = len(s)
                reachable = [False] * n
                reachable[0] = True
                window = 0  # how many reachable indices lie in [i - maxJump, i - minJump]
                for i in range(1, n):
                    if i - minJump >= 0 and reachable[i - minJump]:
                        window += 1
                    if i - maxJump - 1 >= 0 and reachable[i - maxJump - 1]:
                        window -= 1
                    reachable[i] = window > 0 and s[i] == '0'
                return reachable[-1]
        """,
        "brute": """
            def solve(s, minJump, maxJump):
                n = len(s)
                seen, stack = {0}, [0]
                while stack:
                    i = stack.pop()
                    for j in range(i + minJump, min(i + maxJump, n - 1) + 1):
                        if s[j] == '0' and j not in seen:
                            seen.add(j)
                            stack.append(j)
                return n - 1 in seen
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(2, 10)
                s = '0' + ''.join(rng.choice('001') for _ in range(n - 1))
                low = rng.randint(1, n - 1)
                return {'s': s, 'minJump': low, 'maxJump': rng.randint(low, n - 1)}
        """,
        "brief": make_brief(
            "cb-jump-game-vii", "Jumping Along Safe Spots",
            "Can the candidate avoid O(n x maxJump) by counting reachable indices in a sliding window (or BFS with "
            "a moving frontier).",
            ["**A position is reachable** if it's a '0' and some reachable index lies in [i - maxJump, i - "
             "minJump].",
             "**Maintains a running count of reachable indices in that window**, adding and removing as it slides.",
             "**Or BFS** that remembers the farthest index already scanned to avoid rescanning.",
             "**States O(n) time.**"],
            "BFS that rescans every window (O(n x maxJump)); greedy farthest jump.",
            "a correct search with complexity, maybe O(n x maxJump).",
            "the sliding-window count or prefix-sum solution in O(n).",
            "BFS trying every jump from every index: O(n x maxJump).",
            "Sliding window over reachable indices (or prefix sums). O(n).",
            "The last index is '1' (false); minJump = maxJump; a long run of 1s.",
            "a correct but slower search.",
            "the O(n) window with hints.",
            "the O(n) solution unaided.",
        ),
    },
    {
        "slug": "cb-gas-station",
        "title": "Gas Station Circuit",
        "text": "Gas stations stand in a circle. Station i has gas[i] units of fuel, and driving from station i to the next "
                "station costs cost[i]. You start with an empty tank at one station, fill up at each station you reach, "
                "and drive around the circle once clockwise. Return the index of the starting station that lets you "
                "complete the circle, or -1 if none does. If an answer exists, it is unique.",
        "signature": "canCompleteCircuit(gas: list of integers, cost: list of integers) -> integer",
        "constraints": ["1 <= gas.length == cost.length <= 10^5", "0 <= gas[i], cost[i] <= 10^4",
                        "At most one starting station works"],
        "examples": [
            {"input": {"gas": [1, 4, 2], "cost": [2, 1, 3]},
             "explanation": "Starting at station 1 with 4 fuel, the tank holds 3, then 2, then 1 after each leg."},
            {"input": {"gas": [2, 3, 4], "cost": [3, 4, 3]},
             "explanation": "There are 9 units of fuel in total but the circle costs 10."},
        ],
        "compare": "exact",
        "check_input": """
            def check_input(gas, cost):
                n = len(gas)
                starts = 0
                for start in range(n):
                    tank, ok = 0, True
                    for k in range(n):
                        i = (start + k) % n
                        tank += gas[i] - cost[i]
                        if tank < 0:
                            ok = False
                            break
                    starts += ok
                return '' if starts <= 1 else 'more than one starting station works'
        """,
        "solve": """
            def solve(gas, cost):
                if sum(gas) < sum(cost):
                    return -1
                start = tank = 0
                for i in range(len(gas)):
                    tank += gas[i] - cost[i]
                    if tank < 0:
                        start, tank = i + 1, 0
                return start
        """,
        "brute": """
            def solve(gas, cost):
                n = len(gas)
                for start in range(n):
                    tank = 0
                    for k in range(n):
                        i = (start + k) % n
                        tank += gas[i] - cost[i]
                        if tank < 0:
                            break
                    else:
                        return start
                return -1
        """,
        "random_input": """
            def random_input(rng):
                while True:
                    n = rng.randint(1, 5)
                    gas = [rng.randint(0, 5) for _ in range(n)]
                    cost = [rng.randint(0, 5) for _ in range(n)]
                    starts = 0
                    for start in range(n):
                        tank, ok = 0, True
                        for k in range(n):
                            i = (start + k) % n
                            tank += gas[i] - cost[i]
                            if tank < 0:
                                ok = False
                                break
                        starts += ok
                    if starts <= 1:
                        return {'gas': gas, 'cost': cost}
        """,
        "brief": make_brief(
            "cb-gas-station", "Gas Station Circuit",
            "Can the candidate find the one-pass greedy: if the tank goes negative, no station up to here can be the "
            "start, so restart after it; and total fuel decides feasibility.",
            ["**Feasibility**: a circuit exists only if total gas >= total cost.",
             "**One pass**: when the tank drops below zero, the start must be after the current station.",
             "**Explains why skipping those stations is safe.**",
             "**States O(n) time, O(1) space.**"],
            "tries every start in O(n^2) without improvement; ignores the total check.",
            "a correct O(n^2) simulation, or the greedy with a partial argument.",
            "the greedy with both arguments (total check and skipping).",
            "Simulate from every start: O(n^2).",
            "One pass resetting the start when the tank goes negative, plus a total check. O(n).",
            "One station; total exactly equal; the start being the last station.",
            "the O(n^2) simulation.",
            "the greedy with a hint.",
            "the greedy unaided with its proof.",
        ),
    },
    {
        "slug": "cb-hand-of-straights",
        "title": "Split Cards Into Straights",
        "text": "hand lists card values. Return true if the cards can be rearranged into groups of groupSize cards each, "
                "where every group is groupSize consecutive values (like 4, 5, 6), using every card exactly once. "
                "Otherwise return false.",
        "signature": "isNStraightHand(hand: list of integers, groupSize: integer) -> boolean",
        "constraints": ["1 <= hand.length <= 10^4", "0 <= hand[i] <= 10^9", "1 <= groupSize <= hand.length"],
        "examples": [
            {"input": {"hand": [4, 5, 6, 5, 6, 7], "groupSize": 3}, "explanation": "4, 5, 6 and 5, 6, 7."},
            {"input": {"hand": [1, 2, 4], "groupSize": 3}, "explanation": "3 is missing, so 1, 2, 4 isn't a straight."},
        ],
        "compare": "exact",
        "solve": """
            def solve(hand, groupSize):
                if len(hand) % groupSize:
                    return False
                counts = {}
                for card in hand:
                    counts[card] = counts.get(card, 0) + 1
                for card in sorted(counts):
                    need = counts[card]
                    if need == 0:
                        continue
                    for value in range(card, card + groupSize):
                        if counts.get(value, 0) < need:
                            return False
                        counts[value] -= need
                return True
        """,
        "brute": """
            def solve(hand, groupSize):
                cards = sorted(hand)
                while cards:
                    start = cards[0]
                    for value in range(start, start + groupSize):
                        if value not in cards:
                            return False
                        cards.remove(value)
                return True
        """,
        "random_input": """
            def random_input(rng):
                size = rng.randint(1, 3)
                hand = []
                for _ in range(rng.randint(1, 3)):
                    start = rng.randint(0, 5)
                    hand += list(range(start, start + size))
                if rng.random() < 0.4:
                    hand[rng.randrange(len(hand))] = rng.randint(0, 8)
                rng.shuffle(hand)
                return {'hand': hand, 'groupSize': size}
        """,
        "brief": make_brief(
            "cb-hand-of-straights", "Split Cards Into Straights",
            "Can the candidate see that the smallest remaining card must start a group, and implement that greedy "
            "with counts.",
            ["**Checks divisibility** by groupSize first.",
             "**Greedy**: the smallest remaining card must start a straight; consume one of each following value.",
             "**Uses a count map over sorted values** (or a heap) to do it efficiently.",
             "**States O(n log n) time.**"],
            "groups arbitrary cards; doesn't use the smallest card as a start; O(n^2) list removals.",
            "a correct greedy with counts.",
            "the greedy with the argument for why the smallest card must start a group.",
            "Repeatedly remove a straight starting at the smallest card from a sorted list: O(n^2).",
            "Sorted distinct values with counts, consuming whole runs at once. O(n log n).",
            "Size 1 (always true); a hand not divisible by the size; duplicate runs.",
            "a correct greedy with help.",
            "the greedy unaided.",
            "all of Mid with the proof.",
        ),
    },
]
