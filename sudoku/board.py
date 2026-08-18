def is_valid(board, number, row, col):
    """Check whether a number can legally be placed in a cell."""

    # Check row
    for c in range(9):
        if c != col and board[row][c] == number:
            return False

    # Check column
    for r in range(9):
        if r != row and board[r][col] == number:
            return False

    # Check 3x3 box
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3

    for r in range(start_row, start_row + 3):
        for c in range(start_col, start_col + 3):
            if (r, c) != (row, col) and board[r][c] == number:
                return False

    return True


def board_is_valid(board):
    """Check whether the entire Sudoku board is currently valid."""

    for row in range(9):
        for col in range(9):
            value = board[row][col]

            if value != 0:
                if not is_valid(board, value, row, col):
                    return False

    return True


def get_candidates(board, row, col):
    """Return all valid candidate numbers for an empty cell."""

    if board[row][col] != 0:
        return []

    candidates = []

    for number in range(1, 10):
        if is_valid(board, number, row, col):
            candidates.append(number)

    return candidates


def find_best_empty(board):
    """
    Find the empty cell with the fewest possible candidates.

    This uses the Minimum Remaining Values (MRV) heuristic
    to reduce unnecessary backtracking.
    """

    best_cell = None
    best_candidates = None

    for row in range(9):
        for col in range(9):

            if board[row][col] == 0:
                candidates = get_candidates(board, row, col)

                # Dead end
                if len(candidates) == 0:
                    return row, col, []

                if (
                    best_candidates is None
                    or len(candidates) < len(best_candidates)
                ):
                    best_cell = (row, col)
                    best_candidates = candidates

                    # Can't do better than one candidate
                    if len(best_candidates) == 1:
                        return (
                            best_cell[0],
                            best_cell[1],
                            best_candidates,
                        )

    # No empty cells = solved
    if best_cell is None:
        return None

    return (
        best_cell[0],
        best_cell[1],
        best_candidates,
    )