"""Search checks. Run after the board-rules files are available."""

import unittest

from ai import WINDOWS, choose_move, evaluate
from game import GOLD, TEAL, new_board
from test_game import DRAW_HISTORY, replay


class SearchTests(unittest.TestCase):
    def test_heuristic(self):
        self.assertEqual(len(WINDOWS), 69)
        self.assertEqual(evaluate(new_board(), GOLD), 0)
        board = replay([4, 7, 4])
        self.assertGreater(evaluate(board, GOLD), 0)
        self.assertEqual(evaluate(board, GOLD), -evaluate(board, TEAL))

    def test_winning_move_for_either_side(self):
        for history, player in [([1, 7, 2, 7, 3, 6], GOLD), ([7, 1, 7, 2, 6, 3, 5], TEAL)]:
            with self.subTest(player=player):
                board = replay(history)
                self.assertEqual(choose_move(board, player, 2).column, 3)

    def test_blocks_an_immediate_loss(self):
        board = replay([1, 7, 2, 7, 3])
        self.assertEqual(choose_move(board, TEAL, 2).column, 3)

    def test_pruning_matches_minimax_and_preserves_input(self):
        board = replay([4, 3, 4, 5])
        original = [row[:] for row in board]
        baseline = choose_move(board, GOLD, 4, prune=False, center_first=False)
        pruned = choose_move(board, GOLD, 4, center_first=False)
        centered = choose_move(board, GOLD, 4)
        self.assertEqual((pruned.column, pruned.score), (baseline.column, baseline.score))
        self.assertEqual(centered.score, baseline.score)
        self.assertLess(centered.nodes, baseline.nodes)
        self.assertGreater(centered.skipped_children, 0)
        self.assertEqual(board, original)

    def test_terminal_board_returns_no_move(self):
        board = replay([1, 7, 2, 7, 3, 6, 4])
        result = choose_move(board, TEAL, 5)
        self.assertIsNone(result.column)
        self.assertLess(result.score, 0)
        self.assertEqual(result.nodes, 1)
        draw = choose_move(replay(DRAW_HISTORY), GOLD, 4)
        self.assertEqual((draw.column, draw.score, draw.nodes), (None, 0, 1))

    def test_transposition_table_reuses_positions(self):
        board = new_board()
        baseline = choose_move(board, GOLD, 5)
        cached = choose_move(board, GOLD, 5, use_table=True)
        self.assertEqual((cached.column, cached.score), (baseline.column, baseline.score))
        self.assertGreater(cached.cache_hits, 0)
        self.assertLess(cached.nodes - cached.cache_hits, baseline.nodes)
        self.assertEqual(board, new_board())

    def test_iterative_deepening_finishes_each_depth(self):
        board = replay([1, 7, 2, 7, 3])
        original = [row[:] for row in board]
        baseline = choose_move(board, TEAL, 4, prune=False)
        for use_table in (False, True):
            with self.subTest(use_table=use_table):
                result = choose_move(board, TEAL, 4, use_table=use_table, iterative=True)
                self.assertEqual((result.column, result.score), (baseline.column, baseline.score))
                self.assertEqual(result.passes, 4)
                self.assertEqual(board, original)

    def test_bonus_search_leaves_terminal_positions_alone(self):
        result = choose_move(replay(DRAW_HISTORY), GOLD, 5, use_table=True, iterative=True)
        self.assertEqual((result.column, result.score, result.passes, result.cache_hits),
                         (None, 0, 0, 0))
