# Ahmed Raza · Minimax and Alpha–Beta search

## 1. Whole project overview

### What we built

Group 3 built a playable Connect Four game to demonstrate adversarial search. Two players take turns dropping pieces into a six-row, seven-column board. Gravity places each piece in the lowest empty cell of its column. Four or more contiguous pieces of the same color win in any horizontal, vertical or diagonal line. A full board without a win is a draw. Gold starts in both modes. In Human vs AI, the human is Gold and the computer is Teal. In AI vs AI, the program plays both sides and can pause between moves.

### How the four parts fit together

| Part | Files | What happens |
|---|---|---|
| Board rules | `game.py`, `test_game.py` | Create and update the board, reject illegal moves, detect wins and draws. |
| AI search | `ai.py`, `test_ai.py` | Try legal moves, model the other player's replies and select the strongest move found within a depth limit. |
| Desktop GUI | `main.py` | Draw the board, accept mouse or keyboard input, control turns and display search statistics. |
| Evaluation | `experiments.py`, `results/`, `report/` | Run all search settings on the same generated boards, save the measurements, plot them and discuss the results. |

A click or keypress becomes a column index. The GUI asks the rules to place the piece and check for a win or draw. If the other player is an AI, the GUI starts a search on a board snapshot. The AI tries moves with the same rules, undoes simulated moves, and returns its selected column. The GUI then applies that one move to the live board.

### What the AI does

Minimax scores positions from the side choosing the move. That side maximizes the score, and its opponent minimizes it. The search stops at a win, a draw, or its depth limit. At an unfinished leaf, it estimates the position using center occupation and open four-cell windows. Alpha–Beta uses the same scoring and skips branches once their bounds show they cannot improve the decision. Easy, Medium and Hard use 2, 4 and 5 plies. A ply is one move by one player.

The two bonus features are available in both game modes. The transposition table reuses exact scores for repeated states, and iterative deepening searches from depth 1 to the selected limit, using the previous best column as a move-order hint. Both options can be switched independently.

### What the benchmark found

The experiment uses 12 seeded, legal, unfinished positions and depths 1–5. It compares left-first Minimax, left-first Alpha–Beta and center-first Alpha–Beta, for 180 trials. In all 60 position–depth comparisons the three settings agreed on the root score. At depth 5 they averaged 12,814.0, 2,444.6 and 873.7 visited nodes, respectively. Center-first Alpha–Beta therefore saved about 93.2% of the baseline node visits. The benchmark measures search effort on these positions. A larger sample would give a better picture of ordering performance across different situations.

**Quick launch** Run `py main.py` from the complete project folder. Use `py -m unittest -v` to run all thirteen board and search tests.

## 2. My part · The AI agent

**Branch** `ahmed-ai-search`  
**Files** `ai.py` and `test_ai.py`

“My part chooses a move for whichever side is passed into the search. It assumes each side will choose its best available response within the explored tree. It also records how much work the search did.”

### What goes into and comes out of the search

`choose_move(board, player, depth, prune=True, center_first=True)` receives the position and its side to move. It uses `prune=False` for plain Minimax. The ordering flag independently chooses left-to-right or center-first. It copies each board row before making temporary changes. `SearchResult` returns the selected internal column, the root score, visited nodes, effective cutoffs, immediate children skipped, and elapsed milliseconds, cache hits and search passes. A terminal starting board returns no column and counts one node.

### Trace one call to the recursive search

1. Count the current node. If the previous move made a winning line, return a terminal score from the root side's point of view.
2. Gather legal columns in the selected order. If there are none, return a draw score of zero. If the depth has reached zero, call `evaluate()`.
3. Decide whether this is MAX or MIN using `turn == player`. Start with negative infinity for MAX and positive infinity for MIN.
4. Place each candidate piece, search the opponent's turn with one less ply, then clear that cell.
5. Keep a strictly better score and its column. With pruning enabled, update alpha at MAX or beta at MIN. Stop when `alpha >= beta` and there are siblings left to skip.
6. Return the best value found. At the root, return the chosen column as part of the result.

### Terminal and heuristic scoring

A winning move gets magnitude `100_000 + remaining` in the recursive search. A win for the root side is positive and a loss is negative. A faster win leaves more depth unused and receives a larger positive score. A slower loss has a smaller negative magnitude, so it is preferred to an earlier forced loss. A board that was already won when passed to `choose_move()` gets the base score of ±100,000.

At an unfinished leaf, count center-column pieces at +3 for the root side and −3 for its opponent. Then score each of the 69 four-cell windows. A window open to one side earns 1, 8 or 40 for one, two or three pieces. Opponent windows subtract the same amounts. An empty window or window containing both colors contributes zero. The 69 windows come from 24 horizontal, 21 vertical, and 12 for each diagonal direction. The heuristic can value a three-piece window even if gravity prevents an immediate drop into its empty cell. The search itself follows gravity.

### Two traces to rehearse

**Bounds on paper.** A MAX node has left and right MIN children. The left child sees leaves 4 and 6 and returns 4. Alpha is now 4. The right child first evaluates a leaf of 2, so its beta becomes 2. Its true MIN value can only stay at or below 2, so MAX keeps the left branch and the remaining right leaf of 9 is skipped.

**A real tie in the project.** Replay columns `4, 3, 4, 5`. Gold searches at depth 4. Plain left-first Minimax and left-first Alpha–Beta choose human column 3. Center-first Alpha–Beta chooses human column 4. The root score is 28 for all three. Their node counts are 2,759, 848 and 202. This example explains why a benchmark should compare root scores and account for tie-breaking differences.

### Likely follow-up questions

| Question | Answer |
|---|---|
| What is a ply? | One move by either side. Depth two can look at our move and one opposing reply. |
| Why check wins before the heuristic? | A win on the final explored ply deserves the terminal score. |
| Why does center-first help? | It visits promising central moves earlier, which can tighten bounds. It can also be slower on individual positions. |
| Can Alpha–Beta miss a better root move at the same depth? | With correct bounds and the same scoring, it preserves the Minimax root value. Across different move orders, tied columns can differ. |
| What happens to worst-case complexity? | Plain Minimax and Alpha–Beta can both take `O(b^d)` time for branching factor `b` and depth `d`. Ideal ordering can substantially reduce the number of leaves. |
| Why does Hard sometimes choose a weak move? | It explores at most five plies and estimates unfinished leaves. A threat beyond that horizon can change the true value. |
| What prevents changing the human's board? | `choose_move()` copies the rows, then undoes each candidate drop on the copy. |

### Trace the two bonus features

**Transposition table.** Play the histories `1, 2, 3, 4` and `3, 4, 1, 2` from an empty board. Both reach the same Gold and Teal layout with Gold to move. With `use_table=True`, the `search()` wrapper looks for the immutable board, current player, and remaining plies in a dictionary. An exact entry gives back the score and best column immediately. On a miss, `search_position()` does the work. The value of a leaf is exact. An internal value is saved only if it lies strictly inside the original alpha–beta window. A cutoff can tell us only that a value is high enough or low enough, so such a bound cannot be saved as an exact answer. The dictionary lives for one AI decision, and its whole-board keys take extra memory.

**Iterative deepening.** With `iterative=True`, the loop below root validation calls `search()` once at each depth from 1 to the target. For Medium, show the sequence 1, 2, 3, 4. The last pass supplies the move and score. Each pass puts the previous pass's best column first at the root. Score keys include remaining depth, so an exact result for one horizon cannot be substituted for another. There is no time cutoff. Visits and cache hits are counted over all passes.

| Bonus question | Answer |
|---|---|
| Could you use just the board as the key? | The side to move decides whether to maximize or minimize. The remaining depth changes the horizon and terminal scoring. Both belong in the key. |
| What exactly is a cache hit? | A search call returned a stored exact result without running the position's terminal, heuristic or child-search logic again. |
| Does iterative deepening always save time? | Earlier passes cost work. In our depth-5 sample, iterative-only took 926.4 visits on average versus 873.7 fixed-depth. The prior move can improve ordering. |
| Can the final chosen column differ? | Yes, if equally valued moves are reordered. The deepest root score still agrees with fixed-depth Minimax at the same depth. |

### Live demo

Run `py -m unittest -v test_ai` with the rules files available. Show the tactical tests and the three bonus tests for cache reuse, completed passes and terminal input. Open the pruning block and trace the four-leaf example. In the GUI, choose Hard and compare the **cache hits** and **passes** with each bonus switch on or off.
