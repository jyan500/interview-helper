class Solution {
    public char[][] captureRegions(char[][] board) {
        int rows = board.length, cols = board[0].length;
        for (int r = 0; r < rows; r++) {
            keep(board, r, 0);
            keep(board, r, cols - 1);
        }
        for (int c = 0; c < cols; c++) {
            keep(board, 0, c);
            keep(board, rows - 1, c);
        }
        for (char[] row : board) {
            for (int c = 0; c < cols; c++) {
                row[c] = row[c] == '#' ? 'O' : 'X';
            }
        }
        return board;
    }

    private void keep(char[][] board, int r, int c) {
        if (r < 0 || c < 0 || r >= board.length || c >= board[0].length || board[r][c] != 'O') return;
        board[r][c] = '#';
        keep(board, r + 1, c);
        keep(board, r - 1, c);
        keep(board, r, c + 1);
        keep(board, r, c - 1);
    }
}
