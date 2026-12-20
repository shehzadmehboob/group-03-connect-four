"""Run with python -m unittest -v."""

import unittest

from game import GOLD, TEAL, drop_piece, is_draw, new_board, other_player, winning_line

DRAW_HISTORY = [7, 5, 7, 3, 4, 1, 1, 3, 2, 7, 7, 3, 5, 7, 5, 6, 4, 7, 2, 6, 2,
                4, 1, 6, 3, 2, 3, 1, 3, 4, 6, 5, 2, 2, 5, 4, 6, 5, 4, 6, 1, 1]
DIAGONAL_HISTORY = [1, 2, 2, 3, 7, 3, 3, 4, 7, 4, 6, 4, 4]


def replay(moves):
    board = new_board()
    player = GOLD
    for col in moves:
        if winning_line(board) or drop_piece(board, col - 1, player) is None:
            raise ValueError("Invalid test history")
        player = other_player(player)
    return board


class GameTests(unittest.TestCase):
    def test_gravity_and_invalid_columns(self):
        board = new_board()
        for row in reversed(range(6)):
            self.assertEqual(drop_piece(board, 0, GOLD if row % 2 else TEAL), row)
        for col in (0, -1, 7):
            self.assertIsNone(drop_piece(board, col, GOLD))

    def test_horizontal_win(self):
        board = replay([1, 1, 2, 2, 3, 3, 4])
        self.assertEqual(set(winning_line(board)), {(5, col) for col in range(4)})

    def test_vertical_win(self):
        board = replay([1, 2, 1, 2, 1, 2, 1])
        self.assertEqual(set(winning_line(board)), {(row, 0) for row in range(2, 6)})

    def test_both_diagonal_wins(self):
        board = replay(DIAGONAL_HISTORY)
        expected = {(5 - col, col) for col in range(4)}
        self.assertEqual(set(winning_line(board)), expected)
        mirror = replay([8 - col for col in DIAGONAL_HISTORY])
        self.assertEqual(set(winning_line(mirror)), {(row, 6 - col) for row, col in expected})

    def test_full_board_draw(self):
        self.assertFalse(is_draw(replay(DRAW_HISTORY[:-1])))
        board = replay(DRAW_HISTORY)
        self.assertTrue(is_draw(board))
