"""Board rules for a six-row, seven-column game."""

ROWS = 6
COLS = 7
EMPTY, GOLD, TEAL = 0, 1, 2
DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]


def new_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]


def other_player(player):
    return TEAL if player == GOLD else GOLD


def valid_columns(board):
    return [col for col in range(COLS) if board[0][col] == EMPTY]


def drop_piece(board, col, player):
    """Place a piece and return its row, or None if the column is illegal."""
    if not 0 <= col < COLS:
        return None
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            board[row][col] = player
            return row
    return None


def line_through(board, row, col):
    """Return a winning line containing the last piece, if there is one."""
    player = board[row][col]
    if player == EMPTY:
        return []

    for dr, dc in DIRECTIONS:
        line = [(row, col)]
        for direction in (1, -1):
            r, c = row + direction * dr, col + direction * dc
            while 0 <= r < ROWS and 0 <= c < COLS and board[r][c] == player:
                line.append((r, c))
                r += direction * dr
                c += direction * dc
        if len(line) >= 4:
            return line
    return []


def winning_line(board):
    """Check an already-built board when the last move is unknown."""
    for row in range(ROWS):
        for col in range(COLS):
            line = line_through(board, row, col)
            if line:
                return line
    return []


def is_draw(board):
    return not valid_columns(board) and not winning_line(board)
