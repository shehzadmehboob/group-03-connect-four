# Rafiullah · Tkinter GUI and game integration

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

## 2. My part · The desktop interface

**Branch** `rafiullah-gui`  
**File** `main.py`

“My part takes input, keeps track of the current player, shows the board, and calls the AI on computer turns. The board module decides whether a move is legal. The search module decides which AI move to return.”

### Startup and state

The file creates a `tk.Tk()` window, passes it to `GameApp`, then calls `mainloop()` to receive UI events. The canvas draws each cell. Tkinter variables hold the selected mode, separate Gold and Teal difficulty levels, algorithm, center-first setting, game status and last AI statistics. The instance also stores the board, current turn, latest piece, winning coordinates and whether the game is paused or finished. A single worker handles AI calculations.

| Function | Responsibility |
|---|---|
| `reset()` | Clears the board and old scheduled work, returns the turn to Gold and starts AI vs AI in its paused state. |
| `draw()` | Rebuilds the canvas from the current board. Pieces have letters as well as colors. The last piece has an outline, and winning pieces have a thicker outline. |
| `human_turn()` | Allows input only in an unfinished Human vs AI game when Gold is to move. |
| `play_piece()` | Applies the current player's move. It checks win, then draw, then switches turn only if the game is still going. |
| `advance()` | Redraws, updates status and schedules an AI turn when needed. |
| `start_search()` | Reads the current side's depth and selected algorithm and submits a copied board to the worker. |
| `collect_search()` | Checks the worker's future. When ready, it displays the stats and applies the chosen column. |
| `stop_waiting()` and `close()` | Cancel scheduled work, detach pending results and close the window when requested. |

### Follow a click through the app

With a 64-pixel cell width, a click at horizontal position 225 maps to internal column `225 // 64 = 3`, which is column 4 on screen. The click calls `human_move(3)`. If it is the human's turn, `play_piece()` calls `drop_piece()`. A bad drop returns without switching the turn. A good drop stores the coordinates, checks the result, and passes the turn to Teal when play continues.

`advance()` redraws and schedules `start_search()` after about 220 ms. This gives the interface time to show the new board and “AI is thinking.” The worker receives a snapshot and searches in the background. Tkinter checks the future roughly every 25 ms. Once it's ready, the status line shows the depth, visible column number, visited nodes, cutoffs and elapsed time. Applying the returned move runs through `play_piece()` again.

### Explain pause and reset correctly

GUI drawing and live board updates run on the Tkinter thread. The worker calculates a move for the copied board. Canceling the Tkinter callback and discarding the future prevents an old search result from changing a new or paused game. If the worker has already started, it can finish in the background. The app does not need to wait for that calculation before resetting the board. A single worker also prevents simultaneous searches from modifying any shared GUI state.

In Human vs AI, Gold is controlled by the human and its difficulty control is disabled. In AI vs AI, both levels can be chosen and the new game begins paused so the presenter can set them before pressing **Play AI match**. A change to mode, difficulty, algorithm or move ordering resets the board.

### Likely follow-up questions

| Question | Answer |
|---|---|
| How do number keys work? | The button label is one-based. Each binding captures its own zero-based column as a default argument. Numeric input in a combo box is left to that control. |
| Why store the board separately from the canvas? | The board is the game state. The canvas can be cleared and redrawn without changing that state. |
| Why use `after()`? | It schedules a short callback in the event loop so controls and painting remain responsive. |
| Can a human drop during the AI's turn? | `human_turn()` rejects it. It also rejects human drops in AI vs AI and after a result. |
| How does the GUI tell a win from a draw? | It checks the line through the latest piece first. If there is no winning line and no legal column, it announces a draw. |
| Where does the displayed time come from? | It is measured inside `choose_move()`. The 220 ms GUI scheduling delay is separate. |
| Why does the AI move instantly in the benchmark? | `experiments.py` calls the search function directly, independently of Tkinter. |

### Live demo

The **Transposition table** and **Iterative deepening** checkboxes are independent and enabled when the app starts. Changing either starts a fresh board. `start_search()` passes both choices as keyword arguments to the worker. `collect_search()` shows the cache hits and pass count. At Hard, deepening completes five passes. Switching it off executes one depth-5 pass. A zero hit count is possible even when the table is enabled, since results can only be reused when the same key is reached.

Run `py main.py` with the rules and AI modules available. Press **4** in Human vs AI and identify all the numbers on the AI result line. Switch to AI vs AI, choose different levels, then show **Play AI match**, pause, resume and **New game**. Try a reset while an AI turn is pending and point out that the fresh board stays clear until a new move is made.
