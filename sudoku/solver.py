from sudoku.board import find_best_empty


def solve_visual(board):
    """
    Solve a Sudoku puzzle using recursive backtracking.

    Yields each placement and backtrack operation so the
    Pygame interface can visualize the algorithm step-by-step.
    """

    choice = find_best_empty(board)

    # No empty cells remain
    if choice is None:
        return True

    row, col, candidates = choice

    # Empty cell with no valid candidates = dead end
    if len(candidates) == 0:
        return False

    for number in candidates:
        board[row][col] = number

        yield ("place", row, col, number)

        solved = yield from solve_visual(board)

        if solved:
            return True

        # Undo choice
        board[row][col] = 0

        yield ("backtrack", row, col, number)

    return False