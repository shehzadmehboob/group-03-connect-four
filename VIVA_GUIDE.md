# Group 3 viva guide

## A 60-second explanation

“Our game uses a 6 by 7 board. Each player drops a piece into the lowest empty row of a column. We evaluate possible moves with depth-limited Minimax. The root player maximizes the score, and the opponent minimizes it. At a depth limit, we score center control and open four-cell windows. Alpha–Beta pruning skips moves when the current branch cannot improve an earlier decision. In our benchmark, plain Minimax and Alpha–Beta returned the same root score in all 60 board–depth cases. At depth 5, center-first Alpha–Beta explored about 874 nodes on average, compared with 12,814 for plain Minimax.”

## Follow one move through the code

1. Start in `main.py`. Clicking a column calls `human_move`, then `play_piece`.
2. Open `game.py`. `drop_piece` places the disk from the bottom up. `line_through` checks both directions along four axes for a win.
3. Back in `main.py`, the turn switches. The AI receives a copy of the board, and `choose_move` in `ai.py` explores legal columns. The AI searches on a background worker so the window can still redraw.
4. Inside `search`, the code tries a move, recurses, then clears that piece. The AI GUI applies only the returned move to the live board.
5. Open `experiments.py` to show how the same generated histories and depth limits were used for all settings.

## Questions and short answers

| Question | Answer |
|---|---|
| What makes this adversarial search? | The players’ goals conflict. Every score is from the root player’s perspective, so the root player maximizes it and the opponent minimizes it. |
| What is the state? | A 6 × 7 list of lists and the player whose turn it is. Cell values are 0 for empty, 1 for Gold and 2 for Teal. |
| What is a ply? | One move by either player. Depth 4 can look ahead two moves for each player if the game continues that far. |
| Why limit the search? | At most seven columns are legal. Each extra layer can multiply the work, so deeper searches become expensive. |
| Why is there a heuristic? | At the horizon, a position can be unfinished. The heuristic provides an estimated utility so that Minimax can compare those positions. |
| Why exactly 69 windows? | 24 horizontal, 21 vertical, 12 diagonals of each slope. The code generates these coordinates once. |
| How do you score a window? | When it has pieces of only one side, give one, two and three pieces 1, 8 and 40 points respectively. Add for the root player, subtract for its opponent. A mixed window contributes zero. Center pieces are worth ±3 each. |
| Why check terminal results first? | An actual win must dominate heuristic estimates. A last-cell win must take precedence over a full-board draw. |
| Why add the remaining depth to a win? | A quick win leaves more unused plies and gets a higher positive score. A quick loss gets a more negative score, so the AI prefers to delay a forced loss. |
| What are alpha and beta? | Alpha is the best lower bound MAX has found along the path. Beta is the best upper bound MIN has found along the path. When alpha is at least beta, unexplored siblings at that node cannot change an ancestor’s choice. |
| Can move order change the result? | It preserves the exact root score at a fixed depth. On a tie, it can change which equally valued column is picked because the program keeps the first best move. |
| Why start in the center? | Center cells appear in more potential lines, and exploring strong moves earlier can tighten bounds. Some positions favor noncentral tactics, so center-first is a heuristic. |
| Why can fewer cutoffs save more nodes? | A cutoff near the root can avoid a whole subtree. We count cutoff events, skipped immediate children, and total nodes avoided separately. |
| Why do all settings visit the same number at depth 1? | The root evaluates each child directly. There are no deeper reply branches to skip. |
| How did you measure fairness? | Both players use legal moves on the visible board. The program uses no accounts, player history, hidden data or online services. Gold starts, so head-to-head strength studies should swap who goes first. |
| What’s the worst-case complexity? | With branching factor b and depth d, both methods can take O(bᵈ) time. Under ideal ordering Alpha–Beta examines on the order of b^(d/2) leaves in balanced trees. |
| Is Hard unbeatable? | Hard sees only five plies and uses an approximate heuristic. A threat just beyond its horizon can still beat it. |
| Where did you get data? | The program generated 12 legal game histories using seed 344 and kept only unfinished positions. Every search setting sees each exact board and side to move. |
| What limitations matter? | The data are small and randomly generated. Counts describe search effort on those boards. Timings depend on the machine, and the benchmark does not estimate win rate. |
| What is the bonus? | `choose_move_deepening` in `ai.py`: iterative deepening (search depth 1, 2, … in turn) with a transposition table keyed by Zobrist hashing. It gives the same score as Minimax and at depth 8 visited 67.1% fewer nodes than center-first Alpha–Beta. |
| Why does iterative deepening help if it repeats the shallow searches? | Alone it costs more. With the table, the best move found at each depth is tried first at the next, so the deeper search prunes far more. The shallow rounds are cheap compared with the last one. |
| What would you improve next? | Use the deepening search in the GUI with a time limit so Hard searches as deep as time allows. Try tactical ordering that searches immediate wins and blocks first, and measure win rates between difficulty levels with swapped first players. |

## Trace pruning on paper

Draw a MAX root with two MIN children. Give the left MIN child leaves **4 and 6**, and the right MIN child leaves **2 and 9**.

1. The left MIN child returns **4**, so MAX has alpha **4**.
2. The first leaf on the right is **2**, so right MIN has beta **2**. Its true value can only stay at or below 2.
3. Since **4 ≥ 2**, stop searching the right child. MAX chooses the left child with score **4**.
4. If the right leaves are visited in the reverse order, the first leaf is 9 and the 2 must also be explored. The MAX answer stays 4.

## Live demo

1. Run `py main.py`, select Human vs AI, and play column **4**. Point out the AI’s depth, nodes and cutoffs.
2. Switch to AI vs AI, select Easy for Gold and Medium for Teal, and press **Play AI match**. Pause when you want to explain the board and resume until a win or draw.
3. Open `results/summary.csv` and the plots. At depth 5, the mean visits were **12,814**, **2,444.6**, and **873.7** for Minimax, left-first Alpha–Beta, and center-first Alpha–Beta.
4. Open `ai.py` and trace one recursive call. Point out where the board is restored and where the cutoff happens.
5. Bonus: open `results/deepening_summary.csv` or Figure 4 of the report. At depth 8 the table version needed about 6,173 nodes against 18,789 for center-first Alpha–Beta, with the same scores.

Each member should run the project, read all three main Python files, and practice the same explanation. Prepare one example of your own verified work, one limitation, and one test you can explain.
