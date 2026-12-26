class Solution:
    def construct(self, grid):
        def build(row, col, size):
            first = grid[row][col]
            if all(grid[r][c] == first for r in range(row, row + size) for c in range(col, col + size)):
                return Node(first == 1, True)
            half = size // 2
            return Node(True, False, build(row, col, half), build(row, col + half, half),
                        build(row + half, col, half), build(row + half, col + half, half))
        return build(0, 0, len(grid))
