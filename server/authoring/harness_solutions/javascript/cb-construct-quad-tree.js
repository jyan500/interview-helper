var construct = function(grid) {
    const build = (row, col, size) => {
        const first = grid[row][col];
        let same = true;
        for (let r = row; r < row + size && same; r++) {
            for (let c = col; c < col + size; c++) {
                if (grid[r][c] !== first) {
                    same = false;
                    break;
                }
            }
        }
        if (same) {
            return new _Node(first === 1, true, null, null, null, null);
        }
        const half = size / 2;
        return new _Node(true, false, build(row, col, half), build(row, col + half, half),
            build(row + half, col, half), build(row + half, col + half, half));
    };
    return build(0, 0, grid.length);
};
