"""Batch 3: ten Medium problems. See write_batch.py for the shape."""
from authoring.batches.briefs import make_brief

PROBLEMS = [
    {
        "slug": "cb-house-robber",
        "title": "Non-Adjacent Rewards",
        "text": "A row of tasks pays nums[i] for task i. You may take any set of tasks, but never two that are next "
                "to each other in the row. Return the largest total you can earn.",
        "signature": "maxReward(nums: list of integers) -> integer",
        "constraints": ["1 <= nums.length <= 100", "0 <= nums[i] <= 400"],
        "examples": [
            {"input": {"nums": [1, 2, 3, 1]}, "explanation": "Take tasks 0 and 2 for 1 + 3 = 4."},
            {"input": {"nums": [2, 7, 9, 3, 1]}, "explanation": "Take tasks 0, 2 and 4 for 2 + 9 + 1 = 12."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                skip, take = 0, 0
                for value in nums:
                    skip, take = max(skip, take), skip + value
                return max(skip, take)
        """,
        "brute": """
            from itertools import product

            def solve(nums):
                best = 0
                for choice in product((0, 1), repeat=len(nums)):
                    if any(choice[i] and choice[i + 1] for i in range(len(nums) - 1)):
                        continue
                    best = max(best, sum(v for v, chosen in zip(nums, choice) if chosen))
                return best
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(0, 20) for _ in range(rng.randint(1, 10))]}
        """,
        "brief": make_brief(
            "cb-house-robber", "Non-Adjacent Rewards",
            "Can the candidate define a DP state (best total up to position i) and its transition (take i and add "
            "the best up to i - 2, or skip i), then compress it to constant space.",
            ["**States the recurrence** best(i) = max(best(i-1), best(i-2) + nums[i]) and why it covers both "
             "choices.",
             "**Explains why greedy fails** (for example taking every other element, or always the largest).",
             "**Compresses to two variables** and states O(n) time, O(1) space.",
             "**Gets the base cases right** for one and two elements."],
            "greedy choices (alternate positions, or largest first); exponential recursion with no memoization.",
            "a correct DP table or memoized recursion with complexity stated.",
            "the O(1)-space DP derived from the recurrence, with a counterexample to greedy.",
            "Try every valid subset: O(2^n).",
            "DP over positions keeping the best totals with and without the previous task. O(n) time, O(1) space.",
            "One task; all zeros; two large values separated by small ones.",
            "a correct DP, possibly memoized recursion after a hint.",
            "the DP unaided with complexity and base cases.",
            "all of Mid quickly, plus the circular variant (first and last adjacent) or a tree-shaped variant.",
        ),
    },
    {
        "slug": "cb-coin-change",
        "title": "Fewest Coins for an Amount",
        "text": "Given a list of coin values and an amount, return the fewest coins that add up to exactly the "
                "amount, using as many coins of each value as you like. Return -1 if the amount can't be made, and "
                "0 if the amount is 0.",
        "signature": "fewestCoins(coins: list of integers, amount: integer) -> integer",
        "constraints": ["1 <= coins.length <= 12", "1 <= coins[i] <= 2^31 - 1, all different",
                        "0 <= amount <= 10^4"],
        "examples": [
            {"input": {"coins": [1, 2, 5], "amount": 11}, "explanation": "5 + 5 + 1 uses three coins."},
            {"input": {"coins": [2], "amount": 3}, "explanation": "Coins of 2 only make even amounts."},
        ],
        "compare": "exact",
        "solve": """
            def solve(coins, amount):
                fewest = [0] + [None] * amount
                for total in range(1, amount + 1):
                    for coin in coins:
                        if coin <= total and fewest[total - coin] is not None:
                            candidate = fewest[total - coin] + 1
                            if fewest[total] is None or candidate < fewest[total]:
                                fewest[total] = candidate
                return -1 if fewest[amount] is None else fewest[amount]
        """,
        "brute": """
            def solve(coins, amount):
                # breadth-first over amounts reached with 0, 1, 2, ... coins
                reached = {0}
                frontier = [0]
                count = 0
                while frontier:
                    if amount in reached:
                        return count
                    count += 1
                    next_frontier = []
                    for total in frontier:
                        for coin in coins:
                            if total + coin <= amount and total + coin not in reached:
                                reached.add(total + coin)
                                next_frontier.append(total + coin)
                    frontier = next_frontier
                return count if amount in reached else -1
        """,
        "random_input": """
            def random_input(rng):
                return {'coins': rng.sample(range(1, 12), rng.randint(1, 4)), 'amount': rng.randint(0, 30)}
        """,
        "brief": make_brief(
            "cb-coin-change", "Fewest Coins for an Amount",
            "Can the candidate see why greedy (largest coin first) fails and set up an unbounded-knapsack DP over "
            "amounts.",
            ["**Shows greedy failing** with a counterexample (coins [1, 3, 4], amount 6: greedy uses 3 coins, the "
             "best is 2).",
             "**Defines dp[a] = fewest coins for amount a** with dp[0] = 0 and dp[a] = min(dp[a - c] + 1).",
             "**Marks unreachable amounts** and returns -1 correctly.",
             "**States O(amount x coins) time and O(amount) space**; may present it as BFS over amounts."],
            "greedy only; or exponential recursion without memoization.",
            "a correct bottom-up or memoized DP with complexity stated.",
            "the DP with the greedy counterexample, unreachable handling, and the BFS view as an alternative.",
            "Recursively try every coin at each step: exponential.",
            "Bottom-up DP over amounts 0..amount, each taking the minimum over coins. O(amount x coins) time, "
            "O(amount) space.",
            "Amount 0 (0); unreachable amounts (-1); a single coin; coins larger than the amount.",
            "a memoized recursion or DP, possibly after seeing greedy fail.",
            "the bottom-up DP unaided with the -1 case.",
            "all of Mid, with the greedy counterexample ready and the count-the-ways variant contrasted.",
        ),
    },
    {
        "slug": "cb-word-break",
        "title": "Split Into Dictionary Words",
        "text": "Given a string s and a list of dictionary words, return true if s can be split into a sequence of one "
                "or more dictionary words with nothing left over. A word may be used more than once.",
        "signature": "canSplit(s: string, words: list of strings) -> boolean",
        "constraints": ["1 <= s.length <= 300", "1 <= words.length <= 1000", "1 <= words[i].length <= 20",
                        "s and every word contain only lowercase English letters, and the words are all different"],
        "examples": [
            {"input": {"s": "applepenapple", "words": ["apple", "pen"]},
             "explanation": "It splits as apple, pen, apple, reusing apple."},
            {"input": {"s": "catsandog", "words": ["cats", "dog", "sand", "and", "cat"]},
             "explanation": "Both ways to start, cats and cat, eventually leave og, which is not a word."},
        ],
        "compare": "exact",
        "solve": """
            def solve(s, words):
                vocabulary = set(words)
                longest = max(len(word) for word in words)
                can_end = [True] + [False] * len(s)
                for end in range(1, len(s) + 1):
                    for start in range(max(0, end - longest), end):
                        if can_end[start] and s[start:end] in vocabulary:
                            can_end[end] = True
                            break
                return can_end[len(s)]
        """,
        "brute": """
            def solve(s, words):
                def split(rest):
                    if rest == '':
                        return True
                    return any(rest.startswith(word) and split(rest[len(word):]) for word in words)
                return split(s)
        """,
        "random_input": """
            def random_input(rng):
                words = list({''.join(rng.choice('ab') for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 4))})
                if rng.random() < 0.6:
                    s = ''.join(rng.choice(words) for _ in range(rng.randint(1, 4)))
                else:
                    s = ''.join(rng.choice('ab') for _ in range(rng.randint(1, 8)))
                return {'s': s, 'words': words}
        """,
        "brief": make_brief(
            "cb-word-break", "Split Into Dictionary Words",
            "Can the candidate spot overlapping subproblems in a recursive split and memoize on the position, "
            "giving a polynomial DP.",
            ["**Defines can_end[i]: the first i characters split into words**, with can_end[0] = true.",
             "**Uses a set for word lookup** and explains why repeated suffixes make plain recursion exponential.",
             "**States O(n^2) checks** (or O(n x max word length)) and the substring cost; may use a trie.",
             "**Handles reuse of words** and dictionary words that are prefixes of each other."],
            "greedy longest-match (fails on 'cats' vs 'cat' choices); recursion with no memoization.",
            "a correct memoized recursion or bottom-up DP with complexity stated.",
            "the DP with the max-word-length bound or a trie, and a clear account of why memoization works.",
            "Recursively try every dictionary word as the next piece: exponential.",
            "DP over prefix lengths: can_end[e] if some can_end[s] and s[s:e] is a word. O(n x L) checks with "
            "L the longest word.",
            "A word that's a prefix of another (cat / cats); s equal to a single word; no possible split.",
            "memoized recursion or DP after a hint about repeated work.",
            "the DP unaided with complexity.",
            "all of Mid, with the trie or length-bound optimization and the 'return all splits' variant.",
        ),
    },
    {
        "slug": "cb-longest-common-subsequence",
        "title": "Longest Shared Subsequence",
        "text": "Given two strings a and b, return the length of their longest common subsequence. A subsequence is "
                "what remains after deleting any number of characters (possibly none) without changing the order "
                "of the rest. Return 0 if they share no character.",
        "signature": "longestCommonSubsequence(a: string, b: string) -> integer",
        "constraints": ["1 <= a.length, b.length <= 1000", "a and b contain only lowercase English letters"],
        "examples": [
            {"input": {"a": "abcde", "b": "ace"}, "explanation": "ace appears in order in both strings."},
            {"input": {"a": "abc", "b": "def"}, "explanation": "The strings share no character."},
        ],
        "compare": "exact",
        "solve": """
            def solve(a, b):
                previous = [0] * (len(b) + 1)
                for i in range(1, len(a) + 1):
                    current = [0] * (len(b) + 1)
                    for j in range(1, len(b) + 1):
                        if a[i - 1] == b[j - 1]:
                            current[j] = previous[j - 1] + 1
                        else:
                            current[j] = max(previous[j], current[j - 1])
                    previous = current
                return previous[len(b)]
        """,
        "brute": """
            from itertools import combinations

            def solve(a, b):
                def is_subsequence(small, big):
                    position = 0
                    for character in big:
                        if position < len(small) and small[position] == character:
                            position += 1
                    return position == len(small)
                for length in range(min(len(a), len(b)), 0, -1):
                    for picked in combinations(a, length):
                        if is_subsequence(picked, b):
                            return length
                return 0
        """,
        "random_input": """
            def random_input(rng):
                return {'a': ''.join(rng.choice('abc') for _ in range(rng.randint(1, 7))),
                        'b': ''.join(rng.choice('abc') for _ in range(rng.randint(1, 7)))}
        """,
        "brief": make_brief(
            "cb-longest-common-subsequence", "Longest Shared Subsequence",
            "Can the candidate set up a classic two-sequence DP: a state over prefixes of both strings, a "
            "transition on match versus mismatch, and a space reduction.",
            ["**Defines dp[i][j] for the prefixes a[:i] and b[:j]**, with a match extending dp[i-1][j-1] and a "
             "mismatch taking max(dp[i-1][j], dp[i][j-1]).",
             "**Distinguishes subsequence from substring.**",
             "**States O(n x m) time**, and reduces space to O(min(n, m)) with rolling rows.",
             "**Can reconstruct the subsequence** by walking back through the table, if asked."],
            "confuses it with longest common substring; greedy matching of characters in order.",
            "the 2D DP, correct, with complexity stated.",
            "the DP with the rolling-row space reduction and an explanation of the transition.",
            "Try every subsequence of one string against the other: O(2^n x m).",
            "2D DP over prefix pairs; keep two rows. O(n x m) time, O(min(n, m)) space.",
            "No common character (0); identical strings; one string inside the other.",
            "the 2D DP, possibly after defining the state with help.",
            "the DP unaided with complexity.",
            "all of Mid plus the space reduction and reconstruction; relates it to edit distance or diff tools.",
        ),
    },
    {
        "slug": "cb-network-delay-time",
        "title": "Signal Spread Time",
        "text": "A network has n nodes labeled 1 to n. Each entry [u, v, w] in times is a one-way link: a signal at "
                "node u reaches node v w time units later. A signal is sent from node k at time 0 and travels along "
                "every link. Return the time at which the last node receives it, or -1 if some node never does.",
        "signature": "signalTime(times: list of triples of integers [u, v, w], n: integer, k: integer) -> integer",
        "constraints": ["1 <= k <= n <= 100", "1 <= times.length <= 6000", "1 <= u, v <= n and u != v",
                        "0 <= w <= 100", "No link [u, v] appears twice"],
        "examples": [
            {"input": {"times": [[2, 1, 1], [2, 3, 1], [3, 4, 1]], "n": 4, "k": 2},
             "explanation": "Nodes 1 and 3 receive it at time 1, and node 4 at time 2."},
            {"input": {"times": [[1, 2, 1]], "n": 2, "k": 2},
             "explanation": "No link leads from node 2 to node 1."},
        ],
        "compare": "exact",
        "solve": """
            import heapq

            def solve(times, n, k):
                links = {}
                for u, v, w in times:
                    links.setdefault(u, []).append((v, w))
                arrival = {}
                heap = [(0, k)]
                while heap:
                    time, node = heapq.heappop(heap)
                    if node in arrival:
                        continue
                    arrival[node] = time
                    for neighbor, w in links.get(node, []):
                        if neighbor not in arrival:
                            heapq.heappush(heap, (time + w, neighbor))
                return max(arrival.values()) if len(arrival) == n else -1
        """,
        "brute": """
            def solve(times, n, k):
                # Bellman-Ford
                infinity = float('inf')
                arrival = [infinity] * (n + 1)
                arrival[k] = 0
                for _ in range(n):
                    for u, v, w in times:
                        if arrival[u] + w < arrival[v]:
                            arrival[v] = arrival[u] + w
                worst = max(arrival[1:])
                return -1 if worst == infinity else worst
        """,
        "random_input": """
            def random_input(rng):
                n = rng.randint(1, 5)
                pairs = [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]
                chosen = rng.sample(pairs, rng.randint(min(1, len(pairs)), len(pairs)))
                times = [[u, v, rng.randint(0, 6)] for u, v in chosen]
                if not times:
                    return {'times': [], 'n': 1, 'k': 1}
                return {'times': times, 'n': n, 'k': rng.randint(1, n)}
        """,
        "brief": make_brief(
            "cb-network-delay-time", "Signal Spread Time",
            "Can the candidate recognize single-source shortest paths with non-negative weights and implement "
            "Dijkstra correctly, then read the answer as the largest shortest distance.",
            ["**Maps it to shortest paths**: each node's receive time is its shortest distance from k, and the "
             "answer is the maximum.",
             "**Implements Dijkstra with a priority queue**, skipping stale entries.",
             "**Detects unreachable nodes** and returns -1.",
             "**States O(E log V) time**, and can compare with BFS (only for equal weights) and Bellman-Ford."],
            "plain BFS that ignores weights; returns the sum of all weights; misses unreachable nodes.",
            "a correct Dijkstra with complexity stated.",
            "Dijkstra with stale-entry handling, the -1 case, and why BFS or DFS alone would be wrong.",
            "Bellman-Ford: relax every link n - 1 times. O(V x E).",
            "Dijkstra from k with a min-heap; answer is the largest distance if all n nodes are reached. "
            "O(E log V) time, O(V + E) space.",
            "Unreachable nodes (-1); zero-weight links; n = 1 (0); multiple routes where the longer hop count is "
            "faster.",
            "reaches Dijkstra with hints, or a correct Bellman-Ford.",
            "Dijkstra unaided with the -1 case.",
            "all of Mid, discussing negative weights, dense graphs, and heap versus array implementations.",
        ),
    },
    {
        "slug": "cb-anagram-groups",
        "title": "Group Rearranged Words",
        "text": "Given a list of strings, group together the strings that are rearrangements of each other (they use "
                "the same letters, each the same number of times). Return the groups in any order, with the "
                "strings inside each group in any order.",
        "signature": "groupRearrangements(words: list of strings) -> list of lists of strings",
        "constraints": ["1 <= words.length <= 10^4", "0 <= words[i].length <= 100",
                        "words[i] contains only lowercase English letters"],
        "examples": [
            {"input": {"words": ["eat", "tea", "tan", "ate", "nat", "bat"]},
             "explanation": "eat, tea and ate share their letters, as do tan and nat, and bat stands alone."},
            {"input": {"words": ["abc", "bca", "xyz"]},
             "explanation": "abc and bca are rearrangements of each other; xyz is not."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(words):
                groups = {}
                for word in words:
                    counts = [0] * 26
                    for letter in word:
                        counts[ord(letter) - ord('a')] += 1
                    groups.setdefault(tuple(counts), []).append(word)
                return list(groups.values())
        """,
        "brute": """
            def solve(words):
                groups = []
                for word in words:
                    for group in groups:
                        if sorted(group[0]) == sorted(word):
                            group.append(word)
                            break
                    else:
                        groups.append([word])
                return groups
        """,
        "random_input": """
            def random_input(rng):
                return {'words': [''.join(rng.choice('abc') for _ in range(rng.randint(0, 3)))
                                  for _ in range(rng.randint(1, 7))]}
        """,
        "brief": make_brief(
            "cb-anagram-groups", "Group Rearranged Words",
            "Can the candidate choose a canonical key for 'same letters' so grouping becomes a single hash-map "
            "pass.",
            ["**Picks a key every rearrangement shares**: the sorted string, or a 26-count tuple.",
             "**Groups with a map from key to list** in one pass.",
             "**Compares the key costs**: O(k log k) to sort each word versus O(k) to count.",
             "**Handles duplicates and the empty string.**"],
            "compares every pair of words; or uses a key that collides (sum of letter codes).",
            "sorted-string keys in a hash map, complexity stated.",
            "count-tuple keys with the O(n x k) bound and an explanation of why the key is canonical.",
            "Compare each word with a representative of every group: O(n^2 x k log k).",
            "Map each word to its letter-count tuple (or sorted letters) and group. O(n x k) time with counts.",
            "Empty strings; duplicate words; all words in one group; no two words grouped.",
            "a correct hash-map solution with sorted keys.",
            "the hash map unaided with complexity.",
            "all of Mid with count keys and the key-collision pitfalls.",
        ),
    },
    {
        "slug": "cb-products-of-array-discluding-self",
        "title": "Product of All Others",
        "text": "Given a list of integers nums, return a list where position i holds the product of every element of "
                "nums except nums[i]. Do it in O(n) time without using division.",
        "signature": "productOfOthers(nums: list of integers) -> list of integers",
        "constraints": ["2 <= nums.length <= 10^5", "-30 <= nums[i] <= 30",
                        "Every product fits in a 32-bit integer"],
        "examples": [
            {"input": {"nums": [1, 2, 3, 4]},
             "explanation": "Position 0 holds 2 * 3 * 4 = 24, and the others follow the same way."},
            {"input": {"nums": [-1, 1, 0, -3, 3]},
             "explanation": "Every product includes the 0 except the one for position 2, which is -1 * 1 * -3 * 3 = "
                            "9."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums):
                answer = [1] * len(nums)
                running = 1
                for i in range(len(nums)):
                    answer[i] = running
                    running *= nums[i]
                running = 1
                for i in range(len(nums) - 1, -1, -1):
                    answer[i] *= running
                    running *= nums[i]
                return answer
        """,
        "brute": """
            def solve(nums):
                answer = []
                for i in range(len(nums)):
                    product = 1
                    for j, value in enumerate(nums):
                        if j != i:
                            product *= value
                    answer.append(product)
                return answer
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-4, 4) for _ in range(rng.randint(2, 7))]}
        """,
        "brief": make_brief(
            "cb-products-of-array-discluding-self", "Product of All Others",
            "Can the candidate split 'everything except i' into 'everything before i' times 'everything after i' "
            "and compute both in two passes, without division.",
            ["**Uses prefix and suffix products.**",
             "**Explains why division is fragile** (zeros, and the stated ban).",
             "**Reduces extra space to O(1)** beyond the output by folding the suffix pass into the answer.",
             "**States O(n) time** and handles one or more zeros."],
            "uses division (breaks on zero); or the O(n^2) double loop only.",
            "prefix and suffix arrays, correct, O(n) time and O(n) extra space.",
            "the two-pass, O(1) extra space version with zeros handled and explained.",
            "For each position multiply all others: O(n^2).",
            "A forward pass of prefix products into the answer, then a backward pass multiplying in suffix "
            "products. O(n) time, O(1) extra space.",
            "One zero (only that position is non-zero); two zeros (all zero); negatives; length 2.",
            "prefix and suffix arrays with a hint.",
            "the two-pass solution unaided.",
            "the O(1)-extra-space version quickly, with zero cases reasoned out.",
        ),
    },
    {
        "slug": "cb-subarray-sum-equals-k",
        "title": "Count Subarrays With a Given Sum",
        "text": "Given a list of integers nums and an integer k, return how many contiguous, non-empty subarrays of "
                "nums add up to exactly k.",
        "signature": "countSubarrays(nums: list of integers, k: integer) -> integer",
        "constraints": ["1 <= nums.length <= 2 * 10^4", "-1000 <= nums[i] <= 1000", "-10^7 <= k <= 10^7"],
        "examples": [
            {"input": {"nums": [1, 1, 1], "k": 2},
             "explanation": "The subarrays at positions 0 to 1 and 1 to 2 both add up to 2."},
            {"input": {"nums": [1, 2, 3], "k": 3}, "explanation": "[1, 2] and [3] both add up to 3."},
        ],
        "compare": "exact",
        "solve": """
            def solve(nums, k):
                seen = {0: 1}
                running = 0
                count = 0
                for value in nums:
                    running += value
                    count += seen.get(running - k, 0)
                    seen[running] = seen.get(running, 0) + 1
                return count
        """,
        "brute": """
            def solve(nums, k):
                count = 0
                for start in range(len(nums)):
                    for end in range(start, len(nums)):
                        if sum(nums[start:end + 1]) == k:
                            count += 1
                return count
        """,
        "random_input": """
            def random_input(rng):
                return {'nums': [rng.randint(-3, 3) for _ in range(rng.randint(1, 8))], 'k': rng.randint(-3, 4)}
        """,
        "brief": make_brief(
            "cb-subarray-sum-equals-k", "Count Subarrays With a Given Sum",
            "Can the candidate use prefix sums with a hash map of counts, and explain why a sliding window fails "
            "once negative numbers are allowed.",
            ["**Rewrites a subarray sum as a difference of prefix sums**: sum(i..j) = P[j+1] - P[i].",
             "**Counts earlier prefix sums equal to running - k** in a map, seeded with {0: 1}.",
             "**Explains why two pointers / a sliding window don't work** with negatives.",
             "**States O(n) time and O(n) space.**"],
            "a sliding window (wrong with negatives); forgets the {0: 1} seed; counts only once per prefix value.",
            "the prefix-sum hash map, correct, with complexity.",
            "the hash map with the seed explained, the sliding-window counterexample, and edge cases.",
            "Sum every subarray: O(n^2) with running sums.",
            "One pass keeping a map of prefix-sum counts; add the count of running - k at each step. O(n) time, "
            "O(n) space.",
            "k = 0 with zeros in nums; negative numbers; the whole array summing to k.",
            "reaches the prefix-sum map with a hint after the O(n^2) version.",
            "the prefix-sum map unaided with the seed.",
            "all of Mid, plus why the window fails and related variants (longest subarray with sum k).",
        ),
    },
    {
        "slug": "cb-combination-target-sum",
        "title": "Combinations Reaching a Target",
        "text": "Given a list of different positive integers candidates and a target, return every combination of "
                "candidates whose sum is target. A number may be used any number of times. Two combinations are "
                "the same if they use the same numbers the same number of times, so list each only once. Return "
                "the combinations in any order, with the numbers inside each in any order.",
        "signature": "combinationsForTarget(candidates: list of integers, target: integer) -> list of lists of "
                     "integers",
        "constraints": ["1 <= candidates.length <= 30", "2 <= candidates[i] <= 40, all different",
                        "1 <= target <= 40"],
        "examples": [
            {"input": {"candidates": [2, 3, 6, 7], "target": 7}, "explanation": "2 + 2 + 3 = 7, and 7 alone."},
            {"input": {"candidates": [2, 3, 5], "target": 8},
             "explanation": "2 + 2 + 2 + 2, 2 + 3 + 3 and 3 + 5 each make 8."},
        ],
        "compare": "unordered_nested",
        "solve": """
            def solve(candidates, target):
                ordered = sorted(candidates)
                found = []
                path = []

                def search(start, remaining):
                    if remaining == 0:
                        found.append(list(path))
                        return
                    for i in range(start, len(ordered)):
                        if ordered[i] > remaining:
                            break
                        path.append(ordered[i])
                        search(i, remaining - ordered[i])
                        path.pop()

                search(0, target)
                return found
        """,
        "brute": """
            from itertools import combinations_with_replacement

            def solve(candidates, target):
                found = []
                for size in range(1, target // min(candidates) + 1):
                    for combo in combinations_with_replacement(sorted(candidates), size):
                        if sum(combo) == target:
                            found.append(list(combo))
                return found
        """,
        "random_input": """
            def random_input(rng):
                return {'candidates': rng.sample(range(2, 10), rng.randint(1, 4)), 'target': rng.randint(1, 16)}
        """,
        "brief": make_brief(
            "cb-combination-target-sum", "Combinations Reaching a Target",
            "Can the candidate write a backtracking search that generates each combination exactly once, by only "
            "choosing candidates at or after the current index, and prune early.",
            ["**Avoids duplicate orderings** by passing a start index (reuse allowed, so the index doesn't "
             "advance after a pick).",
             "**Prunes** when the remaining target goes negative, or breaks early on sorted candidates.",
             "**Copies the path** when recording a combination.",
             "**Can discuss complexity** in terms of the output size and the target / smallest candidate depth."],
            "generates permutations and de-duplicates afterwards with sets; forgets to copy the path; infinite "
            "recursion on reuse.",
            "correct backtracking with a start index, explained.",
            "backtracking with sorting and early break, a clear complexity discussion, and contrast with the "
            "no-reuse variant.",
            "Enumerate every multiset of candidates up to target / min(candidates) items and keep those that sum "
            "to target.",
            "DFS with a start index and a remaining target; record when it reaches 0, stop when it would go "
            "negative. Exponential in the worst case, bounded by the output size times depth.",
            "No combination (empty list); target equal to a candidate; a candidate larger than the target.",
            "correct backtracking, possibly with de-duplication help.",
            "backtracking with a start index unaided.",
            "all of Mid, with pruning and the variants (each number once, or duplicates in the input).",
        ),
    },
    {
        "slug": "cb-search-for-word",
        "title": "Trace a Word in a Letter Grid",
        "text": "Given a grid of letters and a word, return true if the word can be spelled by a path of cells where "
                "each next cell is directly up, down, left or right of the previous one. A cell may be used at most "
                "once in the path.",
        "signature": "wordInGrid(board: list of lists of characters, word: string) -> boolean",
        "constraints": ["1 <= rows, columns <= 6", "1 <= word.length <= 15",
                        "board and word contain only uppercase English letters"],
        "examples": [
            {"input": {"board": [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]],
                       "word": "ABCCED"},
             "explanation": "It runs A, B, C along the top row, then C and E down the third column, then left to D."},
            {"input": {"board": [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]],
                       "word": "ABCB"},
             "explanation": "After A, B, C the only B nearby is the one already used."},
        ],
        "compare": "exact",
        "diagram": """
            def diagram(board, word):
                return draw_grid(board)
        """,
        "diagram_examples": [0],
        "solve": """
            def solve(board, word):
                rows, columns = len(board), len(board[0])

                def search(r, c, i, used):
                    if board[r][c] != word[i]:
                        return False
                    if i == len(word) - 1:
                        return True
                    used.add((r, c))
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < rows and 0 <= nc < columns and (nr, nc) not in used:
                            if search(nr, nc, i + 1, used):
                                return True
                    used.discard((r, c))
                    return False

                return any(search(r, c, 0, set()) for r in range(rows) for c in range(columns))
        """,
        "brute": """
            from itertools import permutations

            def solve(board, word):
                cells = [(r, c) for r in range(len(board)) for c in range(len(board[0]))]
                if len(word) > len(cells):
                    return False
                for path in permutations(cells, len(word)):
                    if all(board[r][c] == letter for (r, c), letter in zip(path, word)) and all(
                            abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(path, path[1:])):
                        return True
                return False
        """,
        "random_input": """
            def random_input(rng):
                rows, columns = rng.randint(1, 3), rng.randint(1, 3)
                board = [[rng.choice('AB') for _ in range(columns)] for _ in range(rows)]
                word = ''.join(rng.choice('AB') for _ in range(rng.randint(1, 4)))
                return {'board': board, 'word': word}
        """,
        "brief": make_brief(
            "cb-search-for-word", "Trace a Word in a Letter Grid",
            "Can the candidate write a grid DFS with backtracking: mark a cell as used on the way in, unmark it on "
            "the way out, and stop early on a mismatch.",
            ["**Starts a DFS from every cell matching the first letter.**",
             "**Marks and unmarks visited cells** (backtracking) so other paths can reuse them.",
             "**Prunes on mismatch** before recursing.",
             "**States O(rows x columns x 3^L)** time (4 directions, one is where you came from) and O(L) depth."],
            "a visited set that is never cleared, wrongly blocking other paths; allows diagonal moves or reusing a "
            "cell.",
            "a correct backtracking DFS with the complexity roughly stated.",
            "the DFS with clean marking, early pruning, the 3^L bound, and pruning ideas (letter counts, starting "
            "from the rarer end).",
            "Try every sequence of distinct cells of the word's length: factorial in the number of cells.",
            "Backtracking DFS from each matching cell, marking cells in the current path. O(R x C x 3^L) time, "
            "O(L) space.",
            "A one-letter word; a word longer than the number of cells; a path that must turn back on itself "
            "(invalid); repeated letters.",
            "a working DFS, possibly needing help with unmarking.",
            "the backtracking DFS unaided with complexity.",
            "all of Mid with pruning ideas, and the multi-word variant (a trie).",
        ),
    },
]
