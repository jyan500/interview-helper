class Solution {
    captureRegions(board) {
        const rows = board.length;
        const cols = board[0].length;
        const keep = (r, c) => {
            if (r < 0 || c < 0 || r >= rows || c >= cols || board[r][c] !== "O") {
                return;
            }
            board[r][c] = "#";
            keep(r + 1, c);
            keep(r - 1, c);
            keep(r, c + 1);
            keep(r, c - 1);
        };
        for (let r = 0; r < rows; r++) {
            keep(r, 0);
            keep(r, cols - 1);
        }
        for (let c = 0; c < cols; c++) {
            keep(0, c);
            keep(rows - 1, c);
        }
        return board.map((row) => row.map((cell) => (cell === "#" ? "O" : "X")));
    }
}
