# Shehzad Mehboob · Board rules and tests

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

## 2. My part · The board and game rules

**Branch** `shehzad-game-rules`  
**Files** `game.py` and `test_game.py`

“I worked with the part that decides what a legal move is and whether a move ends the game. That same rules code serves every live move and every simulated AI move.”

### Explain the functions in order

| Function | What it does | Point to explain |
|---|---|---|
| `new_board()` | Makes six rows with seven zeros in each row. | The outer comprehension makes a separate list for each row. Reusing one row object would change multiple rows when placing one piece. |
| `other_player(player)` | Switches between Gold `1` and Teal `2`. | The caller uses it after an accepted move. |
| `valid_columns(board)` | Returns zero-based indexes whose top cell is empty. | Gravity ensures a column with a filled top cell is full. |
| `drop_piece(board, col, player)` | Checks the column index and scans from row 5 toward row 0. It writes the first empty cell and returns its row. | This changes the supplied board. An invalid or full column returns `None`. Row `0` is a valid return value. |
| `line_through(board, row, col)` | Checks for a winning line through a known piece. | The return value is a list of coordinates, which the GUI can highlight. |
| `winning_line(board)` | Scans a board when the last move location is unknown. | The AI uses it once at the start to handle a terminal position. |
| `is_draw(board)` | Checks that all columns are full and there is no winning line. | A win on the final empty cell still counts as a win. |

### How the win check works

For each axis, put the last piece in the result list once. Walk in the positive direction while the row and column are in range and the next piece is the same color. Then walk in the negative direction from the original piece. Return the list as soon as its length reaches four or more on one axis.

| Axis | Offset | What changes |
|---|---|---|
| Horizontal | `(0, 1)` | Column only |
| Vertical | `(1, 0)` | Row only |
| Diagonal | `(1, 1)` | Row and column increase together |
| Other diagonal | `(1, -1)` | Row increases as column decreases |

Every new winning line must pass through the most recent piece because that is the only cell that changed. The full-board function is useful when you receive an existing position and its move history is unavailable. Checking one known move keeps each simulated AI turn cheaper than scanning all cells.

### Walk through an actual position

Replay human columns `1, 1, 2, 2, 3, 3, 4`, alternating Gold and Teal. The last move is a Gold drop into column 4, which is internal column `3`. It lands at `(5, 3)`. On the horizontal axis, walking toward internal columns `2`, `1`, and `0` finds three more Gold pieces. The GUI receives four coordinates and announces a Gold win.

Now imagine the connecting piece goes in the middle of a row with matching neighbors on both sides. Walking only one way could miss the win. Also explain that a space or a rival piece immediately ends a walk, so separated pieces cannot count toward the same line.

### What the five rule tests cover

- The gravity test fills one column from bottom to top and checks a full column and out-of-range indexes.
- The horizontal and vertical tests replay legal moves and compare the returned winning coordinates.
- The diagonal test checks one slope, then mirrors every human column using `8 - column` to test the other slope.
- The draw test replays an actual 42-move history. With one move left it checks that the game can continue, then verifies the full final board is a draw.

### Likely follow-up questions

| Question | Answer |
|---|---|
| Why use `row is None` when checking the drop? | A legal piece can land in row zero. A truthiness check would confuse row zero with failure. |
| What happens to the turn after a full-column click? | The drop returns `None` and the GUI leaves the current player and board as they were. |
| Who undoes an AI move? | The AI clears the exact `(row, col)` returned by the drop. The rules module only handles placing it. |
| Can a line of five win? | Yes, because the test is length at least four and every piece collected is contiguous. |
| Does `drop_piece()` end the game? | It handles placement. The GUI and search call the win and draw checks and decide whether to continue. |
| How expensive is a drop? | It scans up to six cells. For a board with variable height, its worst-case cost grows with the number of rows. |

### Live demo

For a bonus question, use the histories `1, 2, 3, 4` and `3, 4, 1, 2`. They reach the same board and the same player to move. The table can reuse an exact score at the same remaining depth. When iterative deepening repeats the search at larger depths, every simulated move still calls the same gravity and winning-line functions.

Run `py -m unittest -v test_game`. Open `line_through()` and trace the horizontal example before pointing out the diagonal mirror test. If asked where the rules fit in the rest of the project, show `play_piece()` in the GUI and the place, recurse, undo sequence in `ai.py`.
