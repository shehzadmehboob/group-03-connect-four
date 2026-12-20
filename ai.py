"""Minimax with optional Alpha-Beta, transposition caching and iterative deepening."""

from dataclasses import dataclass
from math import inf
from time import perf_counter

from game import COLS, DIRECTIONS, EMPTY, ROWS, drop_piece, line_through
from game import other_player, valid_columns, winning_line

DIFFICULTIES = {"Easy": 2, "Medium": 4, "Hard": 5}
CENTER_FIRST = (3, 2, 4, 1, 5, 0, 6)
WIN_SCORE = 100_000
WINDOW_POINTS = (0, 1, 8, 40)


def make_windows():
    """Find the board coordinates of all possible four-cell lines."""
    windows = []
    for row in range(ROWS):
        for col in range(COLS):
            for dr, dc in DIRECTIONS:
                if 0 <= row + 3 * dr < ROWS and 0 <= col + 3 * dc < COLS:
                    windows.append(tuple((row + i * dr, col + i * dc)
                                         for i in range(4)))
    return windows


WINDOWS = make_windows()


def evaluate(board, player):
    """Score a non-terminal board from the root player's perspective."""
    opponent = other_player(player)
    center = [row[COLS // 2] for row in board]
    score = 3 * (center.count(player) - center.count(opponent))

    for window in WINDOWS:
        cells = [board[row][col] for row, col in window]
        own = cells.count(player)
        rival = cells.count(opponent)
        if rival == 0:
            score += WINDOW_POINTS[own]
        elif own == 0:
            score -= WINDOW_POINTS[rival]
    return score


@dataclass
class SearchResult:
    column: int | None = None
    score: int = 0
    nodes: int = 0
    cutoffs: int = 0
    skipped_children: int = 0
    milliseconds: float = 0.0
    cache_hits: int = 0
    passes: int = 0


def choose_move(board, player, depth, prune=True, center_first=True, *,
                use_table=False, iterative=False):
    """Return the best move and search counts without changing the input board."""
    if depth < 1:
        raise ValueError("Depth must be at least 1.")

    start = perf_counter()
    result = SearchResult()
    grid = [row[:] for row in board]
    order = CENTER_FIRST if center_first else range(COLS)
    table = {}
    previous_column = None

    def search(turn, remaining, alpha, beta, last_move):
        result.nodes += 1
        if not use_table:
            return search_position(turn, remaining, alpha, beta, last_move)

        key = (tuple(tuple(row) for row in grid), turn, remaining)
        if key in table:
            result.cache_hits += 1
            return table[key]

        answer = search_position(turn, remaining, alpha, beta, last_move)
        score, column = answer
        # Leaves are exact. For internal results, exclude values on/outside the
        # original window because pruning may have returned only a bound.
        if column is None or alpha < score < beta:
            table[key] = answer
        return answer

    def search_position(turn, remaining, alpha, beta, last_move):
        if last_move is not None and line_through(grid, *last_move):
            # The previous player won. Prefer quicker wins and slower losses.
            value = WIN_SCORE + remaining
            return (-value if turn == player else value), None

        columns = [col for col in order if grid[0][col] == EMPTY]
        if not columns:
            return 0, None
        if remaining == 0:
            return evaluate(grid, player), None

        if last_move is None and previous_column is not None:
            columns.remove(previous_column)
            columns.insert(0, previous_column)

        maximizing = turn == player
        best_score = -inf if maximizing else inf
        best_column = None
        for index, col in enumerate(columns):
            row = drop_piece(grid, col, turn)
            score, _ = search(other_player(turn), remaining - 1, alpha, beta, (row, col))
            grid[row][col] = EMPTY

            # Strict comparisons keep the first move on equal scores.
            if (maximizing and score > best_score) or (not maximizing and score < best_score):
                best_score, best_column = score, col

            if prune:
                if maximizing:
                    alpha = max(alpha, best_score)
                else:
                    beta = min(beta, best_score)

                remaining_children = len(columns) - index - 1
                if alpha >= beta and remaining_children:
                    result.cutoffs += 1
                    result.skipped_children += remaining_children
                    break
        return best_score, best_column

    line = winning_line(grid)
    if line:
        row, col = line[0]
        result.score = WIN_SCORE if grid[row][col] == player else -WIN_SCORE
        result.nodes = 1
    elif not valid_columns(grid):
        result.nodes = 1
    else:
        depths = range(1, depth + 1) if iterative else (depth,)
        for current_depth in depths:
            result.score, result.column = search(player, current_depth, -inf, inf, None)
            result.passes += 1
            previous_column = result.column

    result.milliseconds = (perf_counter() - start) * 1_000
    return result
