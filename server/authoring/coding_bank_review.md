# Coding bank review

62 problems; 0 failing. Each was run against its brute-force solution on its examples and 300 random inputs.

## Height-Balanced Tree Check (cb-balanced-binary-tree)

entry · Trees · based on Balanced Binary Tree · brief: problems/cb-balanced-binary-tree.md

- warning: example 1 explanation cites numbers not in its input or result: ['1', '2']

Given the root of a binary tree, return true if it is height-balanced: at every node, the heights of the left and right subtrees differ by at most 1. An empty tree is balanced.

Function signature:
```
isBalanced(root: root node of a binary tree) -> boolean
```

Example 1:
```
Input: root = [3, 9, 20, null, null, 15, 7]
Result: true
```
Explanation: The root's subtrees have heights 1 and 2, and every other node is balanced too.
```
  3___
 /    \
9     _20
     /   \
    15    7
```

Example 2:
```
Input: root = [1, 2, 2, 3, 3, null, null, 4, 4]
Result: false
```
Explanation: The root's left subtree has height 3 and its right subtree height 1.
```
        __1
       /   \
    __2     2
   /   \
  3     3
 / \
4   4
```

Constraints:
- The examples write the tree in level order, with null for a missing child
- The tree has between 0 and 5000 nodes
- -10^4 <= node value <= 10^4

---

## Cars Arriving in Fleets (cb-car-fleet)

mid · Stack · based on Car Fleet · brief: problems/cb-car-fleet.md

- warning: example 1 explanation cites numbers not in its input or result: ['6']

Cars drive toward a target on a one-lane road where passing is impossible. Car i starts at position[i] and drives at speed[i]. When a car catches up with a slower car ahead, it slows down and drives right behind it, and from then on they form one fleet. A car that catches up exactly at the target joins that fleet. A single car is also a fleet. Return how many fleets arrive at the target.

Function signature:
```
countFleets(target: integer, position: list of integers, speed: list of integers) -> integer
```

Example 1:
```
Input: target = 12, position = [10, 8, 0, 5, 3], speed = [2, 4, 1, 1, 3]
Result: 3
```
Explanation: The cars from 10 and 8 meet at 12, the car from 0 arrives alone, and the cars from 5 and 3 meet at 6 and arrive together.

Example 2:
```
Input: target = 100, position = [0, 2, 4], speed = [4, 2, 1]
Result: 1
```
Explanation: The car from 4 is slowest, and the other two catch it before 100.

Constraints:
- 1 <= position.length <= 10^5
- speed.length == position.length
- 0 <= position[i] < target <= 10^6, all positions different
- 1 <= speed[i] <= 10^6

---

## Ways Up the Staircase (cb-climbing-stairs)

entry · 1-D Dynamic Programming · based on Climbing Stairs · brief: problems/cb-climbing-stairs.md

- warning: example 2 explanation cites numbers not in its input or result: ['1', '2']

You are climbing a staircase with n steps. Each move climbs either 1 or 2 steps. Return the number of distinct sequences of moves that end exactly on the top step.

Function signature:
```
countWays(n: integer) -> integer
```

Example 1:
```
Input: n = 2
Result: 2
```
Explanation: Two single steps, or one double step.

Example 2:
```
Input: n = 3
Result: 3
```
Explanation: The sequences are 1+1+1, 1+2 and 2+1.

Constraints:
- 1 <= n <= 45

---

## Nearby Duplicate Values (cb-contains-duplicate-ii)

entry · Sliding Window · based on Contains Duplicate II · brief: problems/cb-contains-duplicate-ii.md

- warning: example 1 explanation cites numbers not in its input or result: ['0']

Given a list of integers nums and an integer k, return true if two different positions i and j hold the same value and are at most k apart (|i - j| <= k), and false otherwise.

Function signature:
```
hasNearbyDuplicate(nums: list of integers, k: integer) -> boolean
```

Example 1:
```
Input: nums = [1, 2, 3, 1], k = 3
Result: true
```
Explanation: The two 1s are at indices 0 and 3, which are 3 apart.

Example 2:
```
Input: nums = [1, 2, 3, 1, 2, 3], k = 2
Result: false
```
Explanation: Every pair of equal values is 3 positions apart, more than 2.

Constraints:
- 1 <= nums.length <= 10^5
- -10^9 <= nums[i] <= 10^9
- 0 <= k <= 10^5

---

## Slowest Eating Speed (cb-eating-bananas)

mid · Binary Search · based on Koko Eating Bananas · brief: problems/cb-eating-bananas.md

- warning: example 1 explanation cites numbers not in its input or result: ['1', '2']

piles[i] is the number of bananas in pile i, and you have h hours. Each hour you pick one pile and eat up to k bananas from it; if the pile has fewer than k left, you finish it and eat nothing more that hour. Return the smallest whole number k that lets you finish every pile within h hours.

Function signature:
```
minEatingSpeed(piles: list of integers, h: integer) -> integer
```

Example 1:
```
Input: piles = [3, 6, 7, 11], h = 8
Result: 4
```
Explanation: At 4 per hour the piles take 1 + 2 + 2 + 3 = 8 hours; at 3 they would take 10.

Example 2:
```
Input: piles = [30, 11, 23, 4, 20], h = 5
Result: 30
```
Explanation: Five piles in five hours means one hour per pile, so k must cover the largest pile, 30.

Constraints:
- 1 <= piles.length <= 10^4
- piles.length <= h <= 10^9
- 1 <= piles[i] <= 10^9

---

## Evaluate a Postfix Expression (cb-evaluate-reverse-polish-notation)

mid · Stack · based on Evaluate Reverse Polish Notation · brief: problems/cb-evaluate-reverse-polish-notation.md

- warning: example 2 explanation cites numbers not in its input or result: ['2']

tokens is an arithmetic expression in postfix order: each operator comes after its two operands, so ["2", "1", "+"] means 2 + 1. The operators are +, -, * and /, and every other token is an integer. Division between two integers drops the fractional part, rounding toward zero. The expression is valid. Return its value.

Function signature:
```
evaluatePostfix(tokens: list of strings) -> integer
```

Example 1:
```
Input: tokens = ["2", "1", "+", "3", "*"]
Result: 9
```
Explanation: (2 + 1) * 3 = 9.

Example 2:
```
Input: tokens = ["4", "13", "5", "/", "+"]
Result: 6
```
Explanation: 13 / 5 rounds toward zero to 2, and 4 + 2 = 6.

Constraints:
- 1 <= tokens.length <= 10^4
- Each token is +, -, *, / or an integer between -200 and 200
- No division by zero, and every intermediate value fits in a 32-bit integer

---

## Non-Adjacent Rewards (cb-house-robber)

mid · 1-D Dynamic Programming · based on House Robber · brief: problems/cb-house-robber.md

- warning: example 1 explanation cites numbers not in its input or result: ['0']
- warning: example 2 explanation cites numbers not in its input or result: ['0', '4']

A row of tasks pays nums[i] for task i. You may take any set of tasks, but never two that are next to each other in the row. Return the largest total you can earn.

Function signature:
```
maxReward(nums: list of integers) -> integer
```

Example 1:
```
Input: nums = [1, 2, 3, 1]
Result: 4
```
Explanation: Take tasks 0 and 2 for 1 + 3 = 4.

Example 2:
```
Input: nums = [2, 7, 9, 3, 1]
Result: 12
```
Explanation: Take tasks 0, 2 and 4 for 2 + 9 + 1 = 12.

Constraints:
- 1 <= nums.length <= 100
- 0 <= nums[i] <= 400

---

## Island Shoreline Length (cb-island-perimeter)

entry · Graphs · based on Island Perimeter · brief: problems/cb-island-perimeter.md

- warning: example 1 explanation cites numbers not in its input or result: ['7', '28', '12']
- warning: example 2 explanation cites numbers not in its input or result: ['3', '12', '4']

grid is a rectangle of cells where 1 is land and 0 is water. The land cells form one island: every land cell can reach every other through land cells that are up, down, left or right of each other. Each cell is a 1 by 1 square. Return the island's perimeter: the number of cell sides with land on one side and water or the edge of the grid on the other. In the pictures, # is land and . is water.

Function signature:
```
islandPerimeter(grid: list of lists of integers) -> integer
```

Example 1:
```
Input: grid = [[0, 1, 0, 0], [1, 1, 1, 0], [0, 1, 0, 0], [1, 1, 0, 0]]
Result: 16
```
Explanation: The 7 land cells have 28 sides, and 12 of them face another land cell, leaving 16.
```
. # . .
# # # .
. # . .
# # . .
```

Example 2:
```
Input: grid = [[1, 1], [1, 0]]
Result: 8
```
Explanation: The 3 land cells have 12 sides, and 4 of them face another land cell, leaving 8.
```
# #
# .
```

Constraints:
- 1 <= rows, columns <= 100
- grid[r][c] is 0 or 1
- There is at least one land cell, and all land cells are connected

---

## Largest Rectangle Under the Bars (cb-largest-rectangle-in-histogram)

senior · Stack · based on Largest Rectangle In Histogram · brief: problems/cb-largest-rectangle-in-histogram.md

- warning: example 2 explanation cites numbers not in its input or result: ['3']

heights[i] is the height of a bar of width 1, and the bars stand side by side. Return the area of the largest rectangle that fits inside the bars: it covers a run of whole bars, and its height is at most the shortest bar in that run. In the pictures, ## is part of a bar and [] marks the cells of the largest rectangle.

Function signature:
```
largestRectangle(heights: list of integers) -> integer
```

Example 1:
```
Input: heights = [2, 4, 5, 1, 3, 3]
Result: 8
```
Explanation: The bars of heights 4 and 5 hold a rectangle 2 wide and 4 tall, an area of 8.
```
    ##
  [][]
  [][]  ####
##[][]  ####
##[][]######
------------
```

Example 2:
```
Input: heights = [2, 2, 2, 1]
Result: 6
```
Explanation: The three bars of height 2 hold a rectangle 3 wide and 2 tall, an area of 6.
```
[][][]
[][][]##
--------
```

Constraints:
- 1 <= heights.length <= 10^5
- 0 <= heights[i] <= 10^4

---

## Product of All Others (cb-products-of-array-discluding-self)

mid · Arrays & Hashing · based on Product of Array Except Self · brief: problems/cb-products-of-array-discluding-self.md

- warning: example 1 explanation cites numbers not in its input or result: ['0']
- warning: example 2 explanation cites numbers not in its input or result: ['2']

Given a list of integers nums, return a list where position i holds the product of every element of nums except nums[i]. Do it in O(n) time without using division.

Function signature:
```
productOfOthers(nums: list of integers) -> list of integers
```

Example 1:
```
Input: nums = [1, 2, 3, 4]
Result: [24, 12, 8, 6]
```
Explanation: Position 0 holds 2 * 3 * 4 = 24, and the others follow the same way.

Example 2:
```
Input: nums = [-1, 1, 0, -3, 3]
Result: [0, 0, 9, 0, 0]
```
Explanation: Every product includes the 0 except the one for position 2, which is -1 * 1 * -3 * 3 = 9.

Constraints:
- 2 <= nums.length <= 10^5
- -30 <= nums[i] <= 30
- Every product fits in a 32-bit integer

---

## Roman Numeral Value (cb-roman-to-integer)

entry · Math & Geometry · based on Roman to Integer · brief: problems/cb-roman-to-integer.md

- warning: example 1 explanation cites numbers not in its input or result: ['50', '5']
- warning: example 2 explanation cites numbers not in its input or result: ['1000', '900', '90']

Given a Roman numeral, return its value. The symbols are I = 1, V = 5, X = 10, L = 50, C = 100, D = 500 and M = 1000. Symbols are written from largest to smallest and added together, except that a smaller symbol written directly before a larger one is subtracted from it. Only six such pairs are used: IV = 4, IX = 9, XL = 40, XC = 90, CD = 400 and CM = 900.

Function signature:
```
romanToInteger(numeral: string) -> integer
```

Example 1:
```
Input: numeral = "LVIII"
Result: 58
```
Explanation: L = 50, V = 5 and III = 3.

Example 2:
```
Input: numeral = "MCMXCIV"
Result: 1994
```
Explanation: M = 1000, CM = 900, XC = 90 and IV = 4.

Constraints:
- 1 <= numeral.length <= 15
- numeral is a valid Roman numeral for a value from 1 to 3999

---

## Split Into Parts With the Smallest Largest Sum (cb-split-array-largest-sum)

senior · Binary Search · based on Split Array Largest Sum · brief: problems/cb-split-array-largest-sum.md

- warning: example 1 explanation cites numbers not in its input or result: ['14']
- warning: example 2 explanation cites numbers not in its input or result: ['6']

Split the list nums into exactly k non-empty contiguous parts. Among all ways to split it, return the smallest possible value of the largest part's sum.

Function signature:
```
smallestLargestSum(nums: list of integers, k: integer) -> integer
```

Example 1:
```
Input: nums = [7, 2, 5, 10, 8], k = 2
Result: 18
```
Explanation: [7, 2, 5] and [10, 8] have sums 14 and 18, and no split does better than 18.

Example 2:
```
Input: nums = [1, 2, 3, 4, 5], k = 2
Result: 9
```
Explanation: [1, 2, 3] and [4, 5] have sums 6 and 9.

Constraints:
- 1 <= nums.length <= 1000
- 0 <= nums[i] <= 10^6
- 1 <= k <= min(50, nums.length)

---

## Count Subarrays With a Given Sum (cb-subarray-sum-equals-k)

mid · Arrays & Hashing · based on Subarray Sum Equals K · brief: problems/cb-subarray-sum-equals-k.md

- warning: example 1 explanation cites numbers not in its input or result: ['0']

Given a list of integers nums and an integer k, return how many contiguous, non-empty subarrays of nums add up to exactly k.

Function signature:
```
countSubarrays(nums: list of integers, k: integer) -> integer
```

Example 1:
```
Input: nums = [1, 1, 1], k = 2
Result: 2
```
Explanation: The subarrays at positions 0 to 1 and 1 to 2 both add up to 2.

Example 2:
```
Input: nums = [1, 2, 3], k = 3
Result: 2
```
Explanation: [1, 2] and [3] both add up to 3.

Constraints:
- 1 <= nums.length <= 2 * 10^4
- -1000 <= nums[i] <= 1000
- -10^7 <= k <= 10^7

---

## Rainwater Between Walls (cb-trapping-rain-water)

senior · Two Pointers · based on Trapping Rain Water · brief: problems/cb-trapping-rain-water.md

- warning: example 1 explanation cites numbers not in its input or result: ['4', '9', '5']
- warning: example 2 explanation cites numbers not in its input or result: ['1']

Each value in heights is the height of a wall of width 1, standing side by side. Return the total units of water held after it rains. The water level at each position is the lower of the tallest wall at or to its left and the tallest wall at or to its right. In the pictures, # is wall and ~~ represents one unit of water.

Function signature:
```
trappedWater(heights: list of non-negative integers) -> integer
```

Example 1:
```
Input: heights = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
Result: 6
```
Explanation: Positions 2, 4, 6 and 9 hold 1 unit each and position 5 holds 2.
```
              ##
      ##~~~~~~####~~##
  ##~~####~~############
------------------------
```

Example 2:
```
Input: heights = [4, 2, 0, 3, 2, 5]
Result: 9
```
Explanation: The end walls (4 and 5) hold water at level 4 over the middle: 2 + 4 + 1 + 2 = 9.
```
          ##
##~~~~~~~~##
##~~~~##~~##
####~~######
####~~######
------------
```

Constraints:
- 1 <= heights.length <= 2 * 10^4
- 0 <= heights[i] <= 10^5

---

## Group Rearranged Words (cb-anagram-groups)

mid · Arrays & Hashing · based on Group Anagrams · brief: problems/cb-anagram-groups.md


Given a list of strings, group together the strings that are rearrangements of each other (they use the same letters, each the same number of times). Return the groups in any order, with the strings inside each group in any order.

Function signature:
```
groupRearrangements(words: list of strings) -> list of lists of strings
```

Example 1:
```
Input: words = ["eat", "tea", "tan", "ate", "nat", "bat"]
Result: [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
```
Explanation: eat, tea and ate share their letters, as do tan and nat, and bat stands alone.

Example 2:
```
Input: words = ["abc", "bca", "xyz"]
Result: [["abc", "bca"], ["xyz"]]
```
Explanation: abc and bca are rearrangements of each other; xyz is not.

Constraints:
- 1 <= words.length <= 10^4
- 0 <= words[i].length <= 100
- words[i] contains only lowercase English letters

---

## Longest Path in a Binary Tree (cb-binary-tree-diameter)

entry · Trees · based on Diameter of Binary Tree · brief: problems/cb-binary-tree-diameter.md


Given the root of a binary tree, return its diameter: the number of edges on the longest path between any two nodes. The path does not have to pass through the root.

Function signature:
```
diameter(root: root node of a binary tree) -> integer
```

Example 1:
```
Input: root = [1, 2, 3, 4, 5]
Result: 3
```
Explanation: The path 4, 2, 1, 3 has 3 edges.
```
    __1
   /   \
  2     3
 / \
4   5
```

Example 2:
```
Input: root = [1, 2]
Result: 1
```
Explanation: The only path, 1 to 2, has 1 edge.
```
  1
 /
2
```

Constraints:
- The examples write the tree in level order, with null for a missing child
- The tree has between 1 and 10^4 nodes
- -100 <= node value <= 100

---

## Largest Path Sum in a Tree (cb-binary-tree-maximum-path-sum)

senior · Trees · based on Binary Tree Maximum Path Sum · brief: problems/cb-binary-tree-maximum-path-sum.md


A path in a binary tree is a sequence of at least one node where each pair of neighboring nodes is connected by an edge, and no node appears twice. The path does not have to pass through the root. Given the root of a binary tree, return the largest sum of node values on any path.

Function signature:
```
maxPathSum(root: root node of a binary tree) -> integer
```

Example 1:
```
Input: root = [1, 2, 3]
Result: 6
```
Explanation: The path 2, 1, 3 adds up to 6.
```
  1
 / \
2   3
```

Example 2:
```
Input: root = [-3, 4, 5, null, null, -1, 6]
Result: 12
```
Explanation: The path 4, -3, 5, 6 adds up to 12; passing through -3 is still worth it.
```
  -3___
 /     \
4      _5
      /  \
     -1   6
```

Constraints:
- The examples write the tree in level order, with null for a missing child
- The tree has between 1 and 3 * 10^4 nodes
- -1000 <= node value <= 1000

---

## Best Single Trade (cb-buy-and-sell-crypto)

entry · Sliding Window · based on Best Time to Buy And Sell Stock · brief: problems/cb-buy-and-sell-crypto.md


prices[i] is a stock's price on day i. Choose one day to buy and a later day to sell. Return the largest profit you can make, or 0 if no trade makes a profit.

Function signature:
```
maxProfit(prices: list of integers) -> integer
```

Example 1:
```
Input: prices = [7, 1, 5, 3, 6, 4]
Result: 5
```
Explanation: Buy at 1 on day 1 and sell at 6 on day 4 for a profit of 5.

Example 2:
```
Input: prices = [7, 6, 4, 3, 1]
Result: 0
```
Explanation: The price only falls, so no trade makes a profit.

Constraints:
- 1 <= prices.length <= 10^5
- 0 <= prices[i] <= 10^4

---

## Fewest Coins for an Amount (cb-coin-change)

mid · 1-D Dynamic Programming · based on Coin Change · brief: problems/cb-coin-change.md


Given a list of coin values and an amount, return the fewest coins that add up to exactly the amount, using as many coins of each value as you like. Return -1 if the amount can't be made, and 0 if the amount is 0.

Function signature:
```
fewestCoins(coins: list of integers, amount: integer) -> integer
```

Example 1:
```
Input: coins = [1, 2, 5], amount = 11
Result: 3
```
Explanation: 5 + 5 + 1 uses three coins.

Example 2:
```
Input: coins = [2], amount = 3
Result: -1
```
Explanation: Coins of 2 only make even amounts.

Constraints:
- 1 <= coins.length <= 12
- 1 <= coins[i] <= 2^31 - 1, all different
- 0 <= amount <= 10^4

---

## Combinations Reaching a Target (cb-combination-target-sum)

mid · Backtracking · based on Combination Sum · brief: problems/cb-combination-target-sum.md


Given a list of different positive integers candidates and a target, return every combination of candidates whose sum is target. A number may be used any number of times. Two combinations are the same if they use the same numbers the same number of times, so list each only once. Return the combinations in any order, with the numbers inside each in any order.

Function signature:
```
combinationsForTarget(candidates: list of integers, target: integer) -> list of lists of integers
```

Example 1:
```
Input: candidates = [2, 3, 6, 7], target = 7
Result: [[2, 2, 3], [7]]
```
Explanation: 2 + 2 + 3 = 7, and 7 alone.

Example 2:
```
Input: candidates = [2, 3, 5], target = 8
Result: [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
```
Explanation: 2 + 2 + 2 + 2, 2 + 3 + 3 and 3 + 5 each make 8.

Constraints:
- 1 <= candidates.length <= 30
- 2 <= candidates[i] <= 40, all different
- 1 <= target <= 40

---

## Count the Islands (cb-count-number-of-islands)

mid · Graphs · based on Number of Islands · brief: problems/cb-count-number-of-islands.md


grid is a rectangle of cells where 1 is land and 0 is water. An island is a group of land cells connected through neighbors directly up, down, left or right (not diagonally). Return the number of islands. In the pictures, # is land and . is water.

Function signature:
```
countIslands(grid: list of lists of integers) -> integer
```

Example 1:
```
Input: grid = [[1, 1, 1, 1, 0], [1, 1, 0, 1, 0], [1, 1, 0, 0, 0], [0, 0, 0, 0, 0]]
Result: 1
```
Explanation: All the land cells connect into one island.
```
# # # # .
# # . # .
# # . . .
. . . . .
```

Example 2:
```
Input: grid = [[1, 1, 0, 0, 0], [1, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 1]]
Result: 3
```
Explanation: The top-left block, the single cell in the middle and the bottom-right pair are separate.
```
# # . . .
# # . . .
. . # . .
. . . # #
```

Constraints:
- 1 <= rows, columns <= 300
- grid[r][c] is 0 or 1

---

## Finish Every Course (cb-course-schedule)

mid · Graphs · based on Course Schedule · brief: problems/cb-course-schedule.md


There are n courses labeled 0 to n - 1. Each pair [a, b] in prerequisites means course b must be completed before course a. Return true if it is possible to complete every course, and false otherwise.

Function signature:
```
canFinish(n: integer, prerequisites: list of pairs of integers [a, b]) -> boolean
```

Example 1:
```
Input: n = 2, prerequisites = [[1, 0]]
Result: true
```
Explanation: Take course 0, then course 1.

Example 2:
```
Input: n = 2, prerequisites = [[1, 0], [0, 1]]
Result: false
```
Explanation: Each course must be completed before the other, so neither can start.

Constraints:
- 1 <= n <= 2000
- 0 <= prerequisites.length <= 5000
- 0 <= a, b < n and a != b
- No pair appears twice

---

## Days Until a Warmer Day (cb-daily-temperatures)

mid · Stack · based on Daily Temperatures · brief: problems/cb-daily-temperatures.md


temperatures[i] is the temperature on day i. Return a list where position i holds the number of days after day i until a strictly warmer temperature, or 0 if no later day is warmer.

Function signature:
```
daysUntilWarmer(temperatures: list of integers) -> list of integers
```

Example 1:
```
Input: temperatures = [73, 74, 75, 71, 69, 72, 76, 73]
Result: [1, 1, 4, 2, 1, 1, 0, 0]
```
Explanation: Day 2's 75 waits 4 days for the 76; the last two days never see a warmer one.

Example 2:
```
Input: temperatures = [30, 40, 50, 60]
Result: [1, 1, 1, 0]
```
Explanation: Each day is followed by a warmer one, except the last.

Constraints:
- 1 <= temperatures.length <= 10^5
- 30 <= temperatures[i] <= 100

---

## Fewest Leftover Characters (cb-extra-characters-in-a-string)

mid · Tries · based on Extra Characters in a String · brief: problems/cb-extra-characters-in-a-string.md


Given a string s and a list of dictionary words, cover parts of s with non-overlapping substrings that are dictionary words. Characters not covered are left over. Return the smallest possible number of leftover characters.

Function signature:
```
fewestLeftover(s: string, words: list of strings) -> integer
```

Example 1:
```
Input: s = "sayhelloworld", words = ["hello", "world"]
Result: 3
```
Explanation: hello and world are covered, leaving the 3 letters of say.

Example 2:
```
Input: s = "catsxdog", words = ["cat", "cats", "dog"]
Result: 1
```
Explanation: cats and dog are covered, leaving only the x.

Constraints:
- 1 <= s.length <= 50
- 1 <= words.length <= 50
- 1 <= words[i].length <= 50
- s and every word contain only lowercase English letters, and the words are all different

---

## Search a Rotated Sorted List (cb-find-target-in-rotated-sorted-array)

mid · Binary Search · based on Search In Rotated Sorted Array · brief: problems/cb-find-target-in-rotated-sorted-array.md


nums was sorted in increasing order with no duplicates, then rotated: some number of elements from its start (possibly none) were moved, in order, to its end. Given nums and a target, return the index of target in nums, or -1 if it is not there. Your solution must run in O(log n) time.

Function signature:
```
searchRotated(nums: list of integers, target: integer) -> integer
```

Example 1:
```
Input: nums = [4, 5, 6, 7, 0, 1, 2], target = 0
Result: 4
```
Explanation: 0 is at index 4.

Example 2:
```
Input: nums = [4, 5, 6, 7, 0, 1, 2], target = 3
Result: -1
```
Explanation: 3 is not in the list.

Constraints:
- 1 <= nums.length <= 5000
- -10^4 <= nums[i], target <= 10^4
- All values are different

---

## Find the Trusted Person (cb-find-the-town-judge)

entry · Graphs · based on Find the Town Judge · brief: problems/cb-find-the-town-judge.md


There are n people labeled 1 to n. Each pair [a, b] in trust means person a trusts person b. A person is the judge if they trust nobody and every other person trusts them. Return the judge's label, or -1 if no one is the judge.

Function signature:
```
findJudge(n: integer, trust: list of pairs of integers [a, b]) -> integer
```

Example 1:
```
Input: n = 2, trust = [[1, 2]]
Result: 2
```
Explanation: Person 2 trusts no one and is trusted by person 1, the only other person.

Example 2:
```
Input: n = 3, trust = [[1, 3], [2, 3], [3, 1]]
Result: -1
```
Explanation: Person 3 is trusted by everyone else but trusts person 1, so there is no judge.

Constraints:
- 1 <= n <= 1000
- 0 <= trust.length <= 10^4
- 1 <= a, b <= n and a != b
- No pair appears twice

---

## Same Letters Check (cb-is-anagram)

entry · Arrays & Hashing · based on Valid Anagram · brief: problems/cb-is-anagram.md


Given two strings s and t, return true if t contains exactly the same letters as s, each the same number of times (t is a rearrangement of s), and false otherwise.

Function signature:
```
isRearrangement(s: string, t: string) -> boolean
```

Example 1:
```
Input: s = "anagram", t = "nagaram"
Result: true
```
Explanation: Both have three a's and one each of n, g, r and m.

Example 2:
```
Input: s = "rat", t = "car"
Result: false
```
Explanation: t has a c and no t, unlike s.

Constraints:
- 1 <= s.length, t.length <= 5 * 10^4
- s and t contain only lowercase English letters

---

## Palindrome After Cleanup (cb-is-palindrome)

entry · Two Pointers · based on Valid Palindrome · brief: problems/cb-is-palindrome.md


Given a string s, convert every uppercase letter to lowercase and remove every character that is not a letter or a digit. Return true if what remains reads the same forward and backward, and false otherwise.

Function signature:
```
isCleanPalindrome(s: string) -> boolean
```

Example 1:
```
Input: s = "A man, a plan, a canal: Panama"
Result: true
```
Explanation: It becomes amanaplanacanalpanama, which reads the same both ways.

Example 2:
```
Input: s = "race a car"
Result: false
```
Explanation: It becomes raceacar, which does not.

Constraints:
- 1 <= s.length <= 2 * 10^5
- s contains only printable ASCII characters

---

## Reach the Last Position (cb-jump-game)

mid · Greedy · based on Jump Game · brief: problems/cb-jump-game.md


You start at index 0 of a list nums. From index i you may jump forward any number of positions from 0 up to nums[i]. Return true if you can reach the last index, and false otherwise.

Function signature:
```
canReachEnd(nums: list of integers) -> boolean
```

Example 1:
```
Input: nums = [2, 3, 1, 1, 4]
Result: true
```
Explanation: Jump 1 to index 1, then 3 to the last index.

Example 2:
```
Input: nums = [3, 2, 1, 0, 4]
Result: false
```
Explanation: Every route lands on index 3, whose 0 allows no further jump.

Constraints:
- 1 <= nums.length <= 10^4
- 0 <= nums[i] <= 10^5

---

## Smash the Heaviest Stones (cb-last-stone-weight)

entry · Heap / Priority Queue · based on Last Stone Weight · brief: problems/cb-last-stone-weight.md


You are given the weights of some stones. Repeatedly take the two heaviest stones and smash them together. If they weigh the same, both are destroyed; otherwise the lighter one is destroyed and the heavier one's weight drops by the lighter one's weight. Stop when at most one stone is left, and return its weight, or 0 if no stone is left.

Function signature:
```
lastStoneWeight(stones: list of integers) -> integer
```

Example 1:
```
Input: stones = [2, 7, 4, 1, 8, 1]
Result: 1
```
Explanation: 8 and 7 leave 1, then 4 and 2 leave 2, then 2 and 1 leave 1, then 1 and 1 destroy each other, leaving one stone of weight 1.

Example 2:
```
Input: stones = [3, 3]
Result: 0
```
Explanation: The two stones weigh the same, so both are destroyed.

Constraints:
- 1 <= stones.length <= 30
- 1 <= stones[i] <= 1000

---

## Tree Values by Level (cb-level-order-traversal-of-binary-tree)

mid · Trees · based on Binary Tree Level Order Traversal · brief: problems/cb-level-order-traversal-of-binary-tree.md


Given the root of a binary tree, return its values level by level: a list per level, from the root's level down, with each level's values from left to right. Return an empty list for an empty tree.

Function signature:
```
levelOrder(root: root node of a binary tree) -> list of lists of integers
```

Example 1:
```
Input: root = [3, 9, 20, null, null, 15, 7]
Result: [[3], [9, 20], [15, 7]]
```
Explanation: 3 is alone at the top, 9 and 20 are below it, and 15 and 7 are below 20.
```
  3___
 /    \
9     _20
     /   \
    15    7
```

Example 2:
```
Input: root = [1, 2, 3, 4, null, null, 5]
Result: [[1], [2, 3], [4, 5]]
```
Explanation: 4 is 2's left child and 5 is 3's right child, so they share the third level.
```
    1
   / \
  2   3
 /     \
4       5
```

Constraints:
- The examples write the tree in level order, with null for a missing child
- The tree has between 0 and 2000 nodes
- -1000 <= node value <= 1000

---

## Longest Shared Subsequence (cb-longest-common-subsequence)

mid · 2-D Dynamic Programming · based on Longest Common Subsequence · brief: problems/cb-longest-common-subsequence.md


Given two strings a and b, return the length of their longest common subsequence. A subsequence is what remains after deleting any number of characters (possibly none) without changing the order of the rest. Return 0 if they share no character.

Function signature:
```
longestCommonSubsequence(a: string, b: string) -> integer
```

Example 1:
```
Input: a = "abcde", b = "ace"
Result: 3
```
Explanation: ace appears in order in both strings.

Example 2:
```
Input: a = "abc", b = "def"
Result: 0
```
Explanation: The strings share no character.

Constraints:
- 1 <= a.length, b.length <= 1000
- a and b contain only lowercase English letters

---

## Longest Climbing Path in a Grid (cb-longest-increasing-path-in-matrix)

senior · 2-D Dynamic Programming · based on Longest Increasing Path In a Matrix · brief: problems/cb-longest-increasing-path-in-matrix.md


Given a grid of integers, return the number of cells on the longest path where each step moves up, down, left or right (not diagonally, and not off the grid) to a strictly larger value.

Function signature:
```
longestClimb(matrix: list of lists of integers) -> integer
```

Example 1:
```
Input: matrix = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]
Result: 4
```
Explanation: The path through 1, 2, 6 and 9 climbs at every step, starting from the bottom row.
```
9 9 4
6 6 8
2 1 1
```

Example 2:
```
Input: matrix = [[3, 4, 5], [3, 2, 6], [2, 2, 1]]
Result: 4
```
Explanation: 3, 4 and 5 along the top row, then down to 6.
```
3 4 5
3 2 6
2 2 1
```

Constraints:
- 1 <= rows, columns <= 200
- 0 <= matrix[r][c] <= 2^31 - 1

---

## Longest Run of Distinct Characters (cb-longest-substring-without-duplicates)

mid · Sliding Window · based on Longest Substring Without Repeating Characters · brief: problems/cb-longest-substring-without-duplicates.md


Given a string s, return the length of the longest substring (a contiguous run of characters) in which no character appears more than once.

Function signature:
```
longestDistinctRun(s: string) -> integer
```

Example 1:
```
Input: s = "abcabcbb"
Result: 3
```
Explanation: abc is the longest run with no repeated character.

Example 2:
```
Input: s = "pwwkew"
Result: 3
```
Explanation: wke has length 3; pwke has no repeats but isn't contiguous.

Constraints:
- 0 <= s.length <= 5 * 10^4
- s contains English letters, digits, symbols and spaces

---

## Most Water Between Two Lines (cb-max-water-container)

mid · Two Pointers · based on Container With Most Water · brief: problems/cb-max-water-container.md


heights[i] is the height of a vertical line standing at position i. Pick two lines; together with the ground they form a container that holds water up to the shorter line's height, over the distance between them. Return the largest amount of water a container can hold, which is (j - i) * min(heights[i], heights[j]) for lines i < j. In the pictures, | is a line and ~~ is one unit of water in the best container.

Function signature:
```
maxWater(heights: list of integers) -> integer
```

Example 1:
```
Input: heights = [1, 8, 6, 2, 5, 4, 8, 3, 7]
Result: 49
```
Explanation: The lines at positions 1 and 8 are 7 apart and the shorter is 7 tall: 7 * 7 = 49.
```
   |              |
   |~~ ~~ ~~ ~~ ~~|~~ ~~|
   |~~|~~ ~~ ~~ ~~|~~ ~~|
   |~~|~~ ~~|~~ ~~|~~ ~~|
   |~~|~~ ~~|~~|~~|~~ ~~|
   |~~|~~ ~~|~~|~~|~~|~~|
   |~~|~~|~~|~~|~~|~~|~~|
|  |~~|~~|~~|~~|~~|~~|~~|
```

Example 2:
```
Input: heights = [4, 3, 2, 1, 4]
Result: 16
```
Explanation: The two lines of height 4 at the ends are 4 apart: 4 * 4 = 16.
```
|~~ ~~ ~~ ~~|
|~~|~~ ~~ ~~|
|~~|~~|~~ ~~|
|~~|~~|~~|~~|
```

Constraints:
- 2 <= heights.length <= 10^5
- 0 <= heights[i] <= 10^4

---

## Largest Subarray Sum (cb-maximum-subarray)

mid · Greedy · based on Maximum Subarray · brief: problems/cb-maximum-subarray.md


Given a list of integers nums, return the largest sum of any contiguous, non-empty subarray.

Function signature:
```
maxSubarraySum(nums: list of integers) -> integer
```

Example 1:
```
Input: nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
Result: 6
```
Explanation: The subarray [4, -1, 2, 1] adds up to 6.

Example 2:
```
Input: nums = [-3, -1, -2]
Result: -1
```
Explanation: Every value is negative, so the best is the single value -1.

Constraints:
- 1 <= nums.length <= 10^5
- -10^4 <= nums[i] <= 10^4

---

## Attend Every Meeting (cb-meeting-schedule)

entry · Intervals · based on Meeting Rooms · brief: problems/cb-meeting-schedule.md


Given a list of meetings [start, end], return true if one person could attend all of them, which means no two meetings overlap. A meeting that ends exactly when another starts does not overlap it: [1, 3] and [3, 5] can both be attended.

Function signature:
```
canAttendAll(meetings: list of pairs of integers [start, end]) -> boolean
```

Example 1:
```
Input: meetings = [[0, 30], [5, 10], [15, 20]]
Result: false
```
Explanation: [0, 30] overlaps both [5, 10] and [15, 20].

Example 2:
```
Input: meetings = [[7, 10], [2, 4]]
Result: true
```
Explanation: [2, 4] ends before [7, 10] starts.

Constraints:
- 0 <= meetings.length <= 10^4
- 0 <= start < end <= 10^6

---

## Rooms Needed for Meetings (cb-meeting-schedule-ii)

mid · Intervals · based on Meeting Rooms II · brief: problems/cb-meeting-schedule-ii.md


Given a list of meetings [start, end], return the smallest number of rooms needed so that every meeting has a room for its whole time. A meeting that ends at time t frees its room for a meeting that starts at time t.

Function signature:
```
roomsNeeded(meetings: list of pairs of integers [start, end]) -> integer
```

Example 1:
```
Input: meetings = [[0, 30], [5, 10], [15, 20]]
Result: 2
```
Explanation: [0, 30] overlaps the other two, which don't overlap each other.

Example 2:
```
Input: meetings = [[1, 5], [5, 10], [2, 6]]
Result: 2
```
Explanation: [1, 5] and [2, 6] overlap, and [5, 10] can take the room [1, 5] frees at time 5.

Constraints:
- 1 <= meetings.length <= 10^4
- 0 <= start < end <= 10^6

---

## Merge Overlapping Ranges (cb-merge-intervals)

mid · Intervals · based on Merge Intervals · brief: problems/cb-merge-intervals.md


Given a list of intervals [start, end], merge all overlapping intervals and return the result sorted by start. Intervals that touch, like [1, 3] and [3, 5], overlap.

Function signature:
```
mergeRanges(intervals: list of pairs of integers [start, end]) -> list of pairs of integers [start, end]
```

Example 1:
```
Input: intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
Result: [[1, 6], [8, 10], [15, 18]]
```
Explanation: [1, 3] and [2, 6] overlap and merge into [1, 6].

Example 2:
```
Input: intervals = [[4, 7], [1, 4]]
Result: [[1, 7]]
```
Explanation: [1, 4] and [4, 7] touch at 4, so they merge into [1, 7].

Constraints:
- 1 <= number of intervals <= 10^4
- 0 <= start <= end <= 10^4

---

## Merge k Sorted Linked Lists (cb-merge-k-sorted-linked-lists)

senior · Linked List · based on Merge K Sorted Lists · brief: problems/cb-merge-k-sorted-linked-lists.md


Given a list of k singly linked lists, each sorted in non-decreasing order, merge them all into one sorted linked list and return its head.

Function signature:
```
mergeKLists(lists: list of head nodes of sorted linked lists) -> head node of the merged list
```

Example 1:
```
Input: lists = [[1, 4, 5], [1, 3, 4], [2, 6]]
Result: [1, 1, 2, 3, 4, 4, 5, 6]
```
Explanation: Taking the smallest front value across the three lists each time gives the result.

Example 2:
```
Input: lists = []
Result: []
```
Explanation: There are no lists, so the merged list is empty.

Constraints:
- The examples write each linked list as its values from head to tail
- 0 <= k <= 10^4
- Each list has between 0 and 500 nodes, and all lists together at most 10^4
- -10^4 <= node value <= 10^4

---

## Merge Two Sorted Linked Lists (cb-merge-two-sorted-linked-lists)

entry · Linked List · based on Merge Two Sorted Lists · brief: problems/cb-merge-two-sorted-linked-lists.md


Given the heads of two singly linked lists, each sorted in non-decreasing order, merge them into one sorted list by relinking their nodes, and return the head of the merged list.

Function signature:
```
mergeLists(list1: head node of a sorted linked list, list2: head node of a sorted linked list) -> head node of the merged list
```

Example 1:
```
Input: list1 = [1, 2, 4], list2 = [1, 3, 4]
Result: [1, 1, 2, 3, 4, 4]
```
Explanation: Taking the smaller front value each time gives 1, 1, 2, 3, 4, 4.

Example 2:
```
Input: list1 = [], list2 = [0]
Result: [0]
```
Explanation: The first list is empty, so the result is the second.

Constraints:
- The examples write a linked list as its values from head to tail
- Each list has between 0 and 50 nodes
- -100 <= node value <= 100
- Both lists are sorted in non-decreasing order

---

## Smallest Window Containing All Letters (cb-minimum-window-with-characters)

senior · Sliding Window · based on Minimum Window Substring · brief: problems/cb-minimum-window-with-characters.md


Given strings s and t, return the shortest substring of s that contains every character of t, including repeats (each character at least as many times as it appears in t). If several are equally short, return the one that starts first. Return an empty string if there is none. Uppercase and lowercase letters are different characters.

Function signature:
```
smallestWindow(s: string, t: string) -> string
```

Example 1:
```
Input: s = "xaybxcxba", t = "abc"
Result: "cxba"
```
Explanation: cxba at the end contains a, b and c, and every other substring that does is longer.

Example 2:
```
Input: s = "aa", t = "aaa"
Result: ""
```
Explanation: s has two a's, but t needs three.

Constraints:
- 1 <= s.length, t.length <= 10^5
- s and t contain only English letters

---

## Count Peaceful Queen Placements (cb-n-queens-ii)

senior · Backtracking · based on N Queens II · brief: problems/cb-n-queens-ii.md


Return the number of ways to place n queens on an n by n chessboard so that no two queens share a row, a column or a diagonal. In the picture, Q is a queen and . is an empty square.

Function signature:
```
countPlacements(n: integer) -> integer
```

Example 1:
```
Input: n = 4
Result: 2
```
Explanation: There are two placements; one is pictured, and the other is its mirror image.
```
. Q . .
. . . Q
Q . . .
. . Q .
```

Example 2:
```
Input: n = 1
Result: 1
```
Explanation: A single queen on a 1 by 1 board is the only placement.

Constraints:
- 1 <= n <= 9

---

## Signal Spread Time (cb-network-delay-time)

mid · Advanced Graphs · based on Network Delay Time · brief: problems/cb-network-delay-time.md


A network has n nodes labeled 1 to n. Each entry [u, v, w] in times is a one-way link: a signal at node u reaches node v w time units later. A signal is sent from node k at time 0 and travels along every link. Return the time at which the last node receives it, or -1 if some node never does.

Function signature:
```
signalTime(times: list of triples of integers [u, v, w], n: integer, k: integer) -> integer
```

Example 1:
```
Input: times = [[2, 1, 1], [2, 3, 1], [3, 4, 1]], n = 4, k = 2
Result: 2
```
Explanation: Nodes 1 and 3 receive it at time 1, and node 4 at time 2.

Example 2:
```
Input: times = [[1, 2, 1]], n = 2, k = 2
Result: -1
```
Explanation: No link leads from node 2 to node 1.

Constraints:
- 1 <= k <= n <= 100
- 1 <= times.length <= 6000
- 1 <= u, v <= n and u != v
- 0 <= w <= 100
- No link [u, v] appears twice

---

## Rearrangement Inside a String (cb-permutation-string)

mid · Sliding Window · based on Permutation In String · brief: problems/cb-permutation-string.md


Given strings s1 and s2, return true if some contiguous substring of s2 is a rearrangement of s1 (it has the same letters as s1, each the same number of times), and false otherwise.

Function signature:
```
containsRearrangement(s1: string, s2: string) -> boolean
```

Example 1:
```
Input: s1 = "ab", s2 = "eidbaooo"
Result: true
```
Explanation: The substring ba is a rearrangement of ab.

Example 2:
```
Input: s1 = "ab", s2 = "eidboaoo"
Result: false
```
Explanation: No two adjacent letters of s2 are a and b.

Constraints:
- 1 <= s1.length, s2.length <= 10^4
- s1 and s2 contain only lowercase English letters

---

## Remove the Nth Node From the End (cb-remove-node-from-end-of-linked-list)

mid · Linked List · based on Remove Nth Node From End of List · brief: problems/cb-remove-node-from-end-of-linked-list.md


Given the head of a singly linked list and an integer n, remove the n-th node counting from the end of the list (n = 1 is the last node), and return the head of the resulting list.

Function signature:
```
removeFromEnd(head: head node of a singly linked list, n: integer) -> head node of the resulting list
```

Example 1:
```
Input: head = [1, 2, 3, 4, 5], n = 2
Result: [1, 2, 3, 5]
```
Explanation: The second node from the end holds 4, so it is removed.

Example 2:
```
Input: head = [1], n = 1
Result: []
```
Explanation: Removing the only node leaves an empty list.

Constraints:
- The examples write a linked list as its values from head to tail
- The list has between 1 and 30 nodes
- 0 <= node value <= 100
- 1 <= n <= the number of nodes

---

## Reverse a Singly Linked List (cb-reverse-a-linked-list)

entry · Linked List · based on Reverse Linked List · brief: problems/cb-reverse-a-linked-list.md


Given the head of a singly linked list, reverse the list in place and return the new head.

Function signature:
```
reverseList(head: head node of a singly linked list) -> head node of the reversed list
```

Example 1:
```
Input: head = [1, 2, 3, 4, 5]
Result: [5, 4, 3, 2, 1]
```
Explanation: The last node, 5, becomes the head, and every link points the other way.

Example 2:
```
Input: head = [1, 2]
Result: [2, 1]
```
Explanation: Node 2 now points to node 1, which points to nothing.

Constraints:
- The examples write a linked list as its values from head to tail
- The list has between 0 and 5000 nodes
- -5000 <= node value <= 5000

---

## Spoiling Fruit (cb-rotting-fruit)

mid · Graphs · based on Rotting Oranges · brief: problems/cb-rotting-fruit.md


In grid, 0 is an empty cell, 1 is fresh fruit and 2 is spoiled fruit. Every minute, each fresh fruit directly up, down, left or right of a spoiled fruit becomes spoiled. Return the number of minutes until no fresh fruit is left, 0 if there is none at the start, or -1 if some fresh fruit will never spoil.

Function signature:
```
minutesToSpoil(grid: list of lists of integers) -> integer
```

Example 1:
```
Input: grid = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]
Result: 4
```
Explanation: The spoiling spreads from the top-left corner and reaches the bottom-right fruit in minute 4.
```
2 1 1
1 1 0
0 1 1
```

Example 2:
```
Input: grid = [[2, 1, 1], [0, 1, 1], [1, 0, 1]]
Result: -1
```
Explanation: The fruit in the bottom-left corner has no neighbor that can ever spoil it.
```
2 1 1
0 1 1
1 0 1
```

Constraints:
- 1 <= rows, columns <= 10
- grid[r][c] is 0, 1 or 2

---

## Trace a Word in a Letter Grid (cb-search-for-word)

mid · Backtracking · based on Word Search · brief: problems/cb-search-for-word.md


Given a grid of letters and a word, return true if the word can be spelled by a path of cells where each next cell is directly up, down, left or right of the previous one. A cell may be used at most once in the path.

Function signature:
```
wordInGrid(board: list of lists of characters, word: string) -> boolean
```

Example 1:
```
Input: board = [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], word = "ABCCED"
Result: true
```
Explanation: It runs A, B, C along the top row, then C and E down the third column, then left to D.
```
A B C E
S F C S
A D E E
```

Example 2:
```
Input: board = [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], word = "ABCB"
Result: false
```
Explanation: After A, B, C the only B nearby is the one already used.

Constraints:
- 1 <= rows, columns <= 6
- 1 <= word.length <= 15
- board and word contain only uppercase English letters

---

## Find Every Word in a Letter Grid (cb-search-for-word-ii)

senior · Tries · based on Word Search II · brief: problems/cb-search-for-word-ii.md


Given a grid of letters and a list of words, return every word that can be spelled by a path of cells where each next cell is directly up, down, left or right of the previous one, using each cell at most once per word. Return each found word once, in any order.

Function signature:
```
findWords(board: list of lists of characters, words: list of strings) -> list of strings
```

Example 1:
```
Input: board = [["C", "A", "T"], ["R", "O", "D"], ["E", "G", "S"]], words = ["CAT", "COD", "DOG", "DOGS", "CART", "GEAR"]
Result: ["CAT", "DOG", "DOGS"]
```
Explanation: CAT runs along the top row, DOG goes from D left to O and down to G, and DOGS continues right to S; no path of neighboring cells spells the others.
```
C A T
R O D
E G S
```

Example 2:
```
Input: board = [["A", "B"], ["C", "D"]], words = ["ABDC", "ACB"]
Result: ["ABDC"]
```
Explanation: ABDC goes around the square, but in ACB the C and B are not next to each other.
```
A B
C D
```

Constraints:
- 1 <= rows, columns <= 12
- 1 <= words.length <= 3 * 10^4
- 1 <= words[i].length <= 10
- board and words contain only uppercase English letters, and the words are all different

---

## Sorted Insert Position (cb-search-insert-position)

entry · Binary Search · based on Search Insert Position · brief: problems/cb-search-insert-position.md


Given a list nums of distinct integers sorted in increasing order and an integer target, return the index of target if it is in nums. Otherwise, return the index where target would be inserted to keep nums sorted. Your solution must run in O(log n) time.

Function signature:
```
insertPosition(nums: list of integers, target: integer) -> integer
```

Example 1:
```
Input: nums = [1, 3, 5, 6], target = 5
Result: 2
```
Explanation: 5 is at index 2.

Example 2:
```
Input: nums = [1, 3, 5, 6], target = 2
Result: 1
```
Explanation: 2 belongs between 1 and 3, which is index 1.

Constraints:
- 1 <= nums.length <= 10^4
- -10^4 <= nums[i], target <= 10^4
- nums is sorted in increasing order with no duplicates

---

## Maximum of Every Window (cb-sliding-window-maximum)

senior · Sliding Window · based on Sliding Window Maximum · brief: problems/cb-sliding-window-maximum.md


Given a list nums and an integer k, return the maximum of every window of k consecutive values, from the leftmost window to the rightmost.

Function signature:
```
windowMaximums(nums: list of integers, k: integer) -> list of integers
```

Example 1:
```
Input: nums = [4, 2, 12, 3, 8, 1, 7], k = 3
Result: [12, 12, 12, 8, 8]
```
Explanation: The first three windows all contain 12, and the last two, 3 8 1 and 8 1 7, have maximum 8.

Example 2:
```
Input: nums = [9, 1], k = 1
Result: [9, 1]
```
Explanation: Each window holds a single value.

Constraints:
- 1 <= nums.length <= 10^5
- -10^4 <= nums[i] <= 10^4
- 1 <= k <= nums.length

---

## Spiral Order of a Matrix (cb-spiral-matrix)

mid · Math & Geometry · based on Spiral Matrix · brief: problems/cb-spiral-matrix.md


Given a matrix, return all of its values in spiral order: start at the top-left value, go right along the top row, down the right column, left along the bottom row and up the left column, then repeat the same on the remaining inner rectangle until every value has been taken.

Function signature:
```
spiralOrder(matrix: list of lists of integers) -> list of integers
```

Example 1:
```
Input: matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
Result: [1, 2, 3, 6, 9, 8, 7, 4, 5]
```
Explanation: The outer ring gives 1, 2, 3, 6, 9, 8, 7, 4, and the center 5 comes last.
```
1 2 3
4 5 6
7 8 9
```

Example 2:
```
Input: matrix = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
Result: [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
```
Explanation: The outer ring ends at 5, then the inner row gives 6 and 7.
```
 1  2  3  4
 5  6  7  8
 9 10 11 12
```

Constraints:
- 1 <= rows, columns <= 10
- -100 <= matrix[r][c] <= 100

---

## Crossing a Flooding Grid (cb-swim-in-rising-water)

senior · Advanced Graphs · based on Swim In Rising Water · brief: problems/cb-swim-in-rising-water.md


grid is an n by n grid holding each number from 0 to n^2 - 1 exactly once, as the height of each cell. At time t the water everywhere is t deep, and you can move instantly between two cells directly up, down, left or right of each other when both heights are at most t. Starting in the top-left cell, return the smallest time t at which you can reach the bottom-right cell.

Function signature:
```
earliestCrossing(grid: list of lists of integers) -> integer
```

Example 1:
```
Input: grid = [[0, 2], [1, 3]]
Result: 3
```
Explanation: The bottom-right cell has height 3, so nothing earlier than time 3 can work, and at time 3 every cell is covered.
```
0 2
1 3
```

Example 2:
```
Input: grid = [[0, 1, 7], [8, 2, 9], [5, 3, 4]]
Result: 4
```
Explanation: At time 4 the route 0, 1, 2, 3, 4 is all covered; the cells 7, 8 and 9 are never needed.
```
0 1 7
8 2 9
5 3 4
```

Constraints:
- 1 <= n <= 50
- grid holds each integer from 0 to n^2 - 1 exactly once

---

## Tasks With a Cooldown (cb-task-scheduling)

mid · Heap / Priority Queue · based on Task Scheduler · brief: problems/cb-task-scheduling.md


tasks lists jobs by their letter, and every job takes one time unit. Jobs can run in any order, and the processor may also sit idle for a unit. After a job with some letter runs, at least n time units must pass before another job with the same letter runs: if one runs at time t, the next can run at time t + n + 1 at the earliest. Return the fewest time units needed to run every job.

Function signature:
```
leastTime(tasks: list of characters, n: integer) -> integer
```

Example 1:
```
Input: tasks = ["A", "A", "A", "B", "B", "B"], n = 2
Result: 8
```
Explanation: A, B, idle, A, B, idle, A, B takes 8 units.

Example 2:
```
Input: tasks = ["A", "C", "A", "B", "D", "B"], n = 1
Result: 6
```
Explanation: A, B, A, B, C, D needs no idle time.

Constraints:
- 1 <= tasks.length <= 10^4
- tasks[i] is an uppercase English letter
- 0 <= n <= 100

---

## Triplets Summing to Zero (cb-three-integer-sum)

mid · Two Pointers · based on 3Sum · brief: problems/cb-three-integer-sum.md


Given a list of integers nums, return every distinct triplet of values taken from three different positions that adds up to 0. Triplets with the same values count as the same, so list each only once. Return the triplets in any order, with the values inside each in any order.

Function signature:
```
zeroTriplets(nums: list of integers) -> list of lists of three integers
```

Example 1:
```
Input: nums = [-1, 0, 1, 2, -1, -4]
Result: [[-1, -1, 2], [-1, 0, 1]]
```
Explanation: -1 + -1 + 2 and -1 + 0 + 1 are the only distinct triplets that make 0.

Example 2:
```
Input: nums = [0, 1, 1]
Result: []
```
Explanation: The only triplet adds up to 2.

Constraints:
- 3 <= nums.length <= 3000
- -10^5 <= nums[i] <= 10^5

---

## Pair With Target Sum (cb-two-integer-sum)

entry · Arrays & Hashing · based on Two Sum · brief: problems/cb-two-integer-sum.md


Given a list of integers nums and an integer target, return the indices of the two different positions whose values add up to target, smaller index first. Exactly one such pair exists.

Function signature:
```
pairWithSum(nums: list of integers, target: integer) -> list of two integers
```

Example 1:
```
Input: nums = [2, 7, 11, 15], target = 9
Result: [0, 1]
```
Explanation: nums[0] + nums[1] = 2 + 7 = 9.

Example 2:
```
Input: nums = [3, 2, 4], target = 6
Result: [1, 2]
```
Explanation: nums[1] + nums[2] = 2 + 4 = 6; the 3 can't be used twice.

Constraints:
- 2 <= nums.length <= 10^4
- -10^9 <= nums[i], target <= 10^9
- Exactly one pair of positions adds up to target

---

## Check a Binary Search Tree (cb-valid-binary-search-tree)

mid · Trees · based on Validate Binary Search Tree · brief: problems/cb-valid-binary-search-tree.md


Given the root of a binary tree, return true if it is a valid binary search tree: for every node, every value in its left subtree is strictly less than the node's value, and every value in its right subtree is strictly greater.

Function signature:
```
isValidBST(root: root node of a binary tree) -> boolean
```

Example 1:
```
Input: root = [2, 1, 3]
Result: true
```
Explanation: 1 is less than 2, and 3 is greater.
```
  2
 / \
1   3
```

Example 2:
```
Input: root = [5, 1, 4, null, null, 3, 6]
Result: false
```
Explanation: 4 and 3 are in 5's right subtree but are smaller than 5.
```
  5__
 /   \
1     4
     / \
    3   6
```

Constraints:
- The examples write the tree in level order, with null for a missing child
- The tree has between 1 and 10^4 nodes
- -2^31 <= node value <= 2^31 - 1

---

## Palindrome With One Deletion (cb-valid-palindrome-ii)

entry · Two Pointers · based on Valid Palindrome II · brief: problems/cb-valid-palindrome-ii.md


Given a string s, return true if s can become a palindrome by deleting at most one character, and false otherwise.

Function signature:
```
almostPalindrome(s: string) -> boolean
```

Example 1:
```
Input: s = "abca"
Result: true
```
Explanation: Deleting the c leaves aba, a palindrome.

Example 2:
```
Input: s = "abc"
Result: false
```
Explanation: No single deletion leaves a palindrome, and abc isn't one.

Constraints:
- 1 <= s.length <= 10^5
- s contains only lowercase English letters

---

## Balanced Brackets (cb-validate-parentheses)

entry · Stack · based on Valid Parentheses · brief: problems/cb-validate-parentheses.md


Given a string made only of the characters ( ) [ ] { }, return true if it is valid and false otherwise. It is valid when every opening bracket is closed by a bracket of the same type, the most recently opened bracket is always the first to close, and every closing bracket has a matching opening bracket.

Function signature:
```
isValid(s: string) -> boolean
```

Example 1:
```
Input: s = "([]{})"
Result: true
```
Explanation: [ ] and { } close inside ( ), each by its own type.

Example 2:
```
Input: s = "([)]"
Result: false
```
Explanation: The ) arrives while [ is the most recently opened bracket.

Constraints:
- 1 <= s.length <= 10^4
- s contains only the characters ( ) [ ] { }

---

## Split Into Dictionary Words (cb-word-break)

mid · 1-D Dynamic Programming · based on Word Break · brief: problems/cb-word-break.md


Given a string s and a list of dictionary words, return true if s can be split into a sequence of one or more dictionary words with nothing left over. A word may be used more than once.

Function signature:
```
canSplit(s: string, words: list of strings) -> boolean
```

Example 1:
```
Input: s = "applepenapple", words = ["apple", "pen"]
Result: true
```
Explanation: It splits as apple, pen, apple, reusing apple.

Example 2:
```
Input: s = "catsandog", words = ["cats", "dog", "sand", "and", "cat"]
Result: false
```
Explanation: Both ways to start, cats and cat, eventually leave og, which is not a word.

Constraints:
- 1 <= s.length <= 300
- 1 <= words.length <= 1000
- 1 <= words[i].length <= 20
- s and every word contain only lowercase English letters, and the words are all different

---

## Shortest Word Ladder (cb-word-ladder)

senior · Graphs · based on Word Ladder · brief: problems/cb-word-ladder.md


A ladder from begin to end is a sequence of words that starts with begin, ends with end, and where each word after the first is in words and differs from the word before it in exactly one letter position. Return the number of words in the shortest ladder, counting both begin and end, or 0 if no ladder exists. begin itself does not need to be in words.

Function signature:
```
ladderLength(begin: string, end: string, words: list of strings) -> integer
```

Example 1:
```
Input: begin = "cold", end = "warm", words = ["cord", "card", "ward", "warm", "worm", "word", "wore"]
Result: 5
```
Explanation: One shortest ladder is cold, cord, card, ward, warm.

Example 2:
```
Input: begin = "abc", end = "xyz", words = ["abd", "xyz"]
Result: 0
```
Explanation: No chain of one-letter changes through the list connects abc to xyz.

Constraints:
- 1 <= begin.length <= 10
- end and every word have the same length as begin
- 1 <= words.length <= 5000
- All words are lowercase, all different, and begin != end

---
