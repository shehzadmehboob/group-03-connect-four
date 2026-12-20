# Group 3 · Complete Connect Four viva guide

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

## 2. Project introduction for the viva

“Group 3 built a Connect Four game in Python. We used depth-limited Minimax to select the AI's move and Alpha–Beta pruning to reduce the search. Our GUI supports a person playing the AI and two AI players playing each other. We ran three settings on the same 12 positions at five depths. At depth 5, center-first Alpha–Beta visited about 874 nodes on average versus 12,814 for plain Minimax. The search settings agreed on the root value in all 60 position–depth groups.”

**Project goal** Implement the game correctly, explain how the AI chooses a move, and measure the effect of pruning and move ordering on search work.

**Game type** Deterministic, turn-taking, two-player, perfect information and adversarial. Both players see the board. Moves have predictable results and each player wants a different outcome. Human vs AI and AI vs AI use the same rules.

| Member | Responsibility | Branch |
|---|---|---|
| Shehzad Mehboob | Board representation, rules and board tests | `shehzad-game-rules` |
| Ahmed Raza | Minimax, Alpha–Beta, heuristic and search tests | `ahmed-ai-search` |
| Rafiullah | Tkinter controls, game flow and search display | `rafiullah-gui` |
| Roman Fatima | Generated boards, benchmark, plots and report | `roman-evaluation-report` |

## 3. Board rules and representation

The state for a search is the board together with the player to move. The board is a list of six separate lists of seven integers. The values are `0` for empty, `1` for Gold and `2` for Teal. Row `0` is the top and row `5` is the bottom. On screen, columns are 1 to 7. Internally, they are 0 to 6. For example, the visible center column 4 is index 3 in the code.

- `new_board()` creates the six independent rows. `other_player()` switches colors.
- `valid_columns()` checks each column's top cell. If the top is occupied on a legal board, the column is full.
- `drop_piece()` validates the index and scans upward from the bottom. It changes the board and returns the placed row, or `None` if the move is illegal. Checking for `None` explicitly matters because row zero is legal.
- `line_through()` checks the latest piece along horizontal, vertical and both diagonal axes. It walks in both directions on each axis and returns the connected coordinates when their length is at least four.
- `winning_line()` scans an existing board when no last-move coordinate was supplied. `is_draw()` checks that all columns are full and there is no winning line.

**Worked move sequence** Play `1, 1, 2, 2, 3, 3, 4` starting with Gold. The final move lands in `(5, 3)` in internal coordinates and connects Gold at internal columns 0–3 on the bottom row. A win takes precedence if the final empty cell completes a line. The winning list lets the GUI highlight the pieces.

## 4. Minimax, heuristic and Alpha–Beta

### How to explain ordinary Minimax

Every node represents a board and whose turn comes next. Each child represents one legal drop. All scores are measured from the perspective of the side that called `choose_move()`. Its turns are MAX. The other side's turns are MIN.

`choose_move()` copies the board rows, decides which order to try columns, and checks whether the starting board already has a winner or is full. The nested `search()` counts the visit and checks these outcomes in order:

1. If the last move won, return a terminal value. A root-side win is positive and an opposing win is negative. The magnitude is `100_000 + remaining` inside recursion.
2. If the board is full, return zero for the draw.
3. If the remaining depth is zero, score the unfinished board with `evaluate()`.
4. Otherwise, for each legal column, drop a piece, recurse with the opposite side and one fewer ply, then clear that same cell. MAX keeps the highest score and MIN keeps the lowest.

**Why add remaining depth?** At depth 2, an immediate win leaves depth 1 and scores 100,001. Quicker wins leave more unused depth. An earlier loss is more negative, so among forced losses MAX prefers a later one. A board already won at entry receives the base terminal value and no move.

**Difficulty** Easy searches 2 plies, Medium 4, and Hard 5. A ply is one player's move. Depth 4 can explore up to four total moves along a branch, which is two turns per side unless the game ends sooner. The horizon can hide a tactic at any setting.

### How to calculate a heuristic score

For nonterminal leaves, each center-column piece counts +3 for the root side or −3 for its opponent. Then evaluate 69 four-cell windows. There are 24 horizontal, 21 vertical and 12 on each diagonal slope. The code precomputes the coordinates once.

| Window | Contribution |
|---|---:|
| Empty or contains both colors | 0 |
| Only the root side, 1 / 2 / 3 pieces | +1 / +8 / +40 |
| Only the opposing side, 1 / 2 / 3 pieces | −1 / −8 / −40 |

For example, a window of Gold, Gold, empty, empty contributes +8 when Gold is the root side. A second window of three Teal pieces and one empty contributes −40. Each window is scored on its own, so pieces may contribute through overlapping windows. Terminal outcomes use the much larger win/loss score. The weights are hand chosen. An open window can look promising even if gravity prevents using its empty cell immediately.

### How Alpha–Beta skips work

Start alpha at negative infinity and beta at positive infinity. Alpha is the best lower bound MAX has found along the path. Beta is the best upper bound MIN has found. When `alpha >= beta`, remaining siblings cannot improve the relevant ancestor's decision. The code updates bounds only when pruning is enabled, so both algorithms share the same terminal logic and heuristic.

**Trace it aloud**

1. A MAX root has two MIN children. The first child has leaves 4 and 6. MIN returns 4 and MAX raises alpha to 4.
2. The second MIN child first sees leaf 2, so beta becomes 2. That child's value is at most 2.
3. MAX already has 4, so the second child's other leaf, 9, can be skipped. The answer is 4.
4. If the second child checks 9 first, the bound of 9 cannot trigger the same cutoff. It must also see 2. The decision stays the same.

Center-first checks visible columns `4, 3, 5, 2, 6, 1, 7`. The left-first order checks 1 through 7. Promising moves reached early can tighten bounds faster. Strict score comparisons make equal-valued moves keep the first candidate. In the real position `4, 3, 4, 5`, depth-4 Minimax left-first selects column 3 and Alpha–Beta center-first selects 4. Both score 28.

**Complexity** If `b` is the branching factor and `d` the depth, plain Minimax and worst-case Alpha–Beta both have `O(b^d)` time. Good ordering can save many visits. The board has at most seven legal moves, often fewer later. This implementation follows one recursive path at a time and undoes moves, so it does not store a fully built search tree.

### Explain both bonus features

- **Transposition table.** Histories `1, 2, 3, 4` and `3, 4, 1, 2` reach the same board and leave Gold to move. The dictionary uses the board, current player and remaining depth as its key. The table lives for one decision and stores exact scores with their columns. Leaf scores are exact. Internal scores must land strictly inside the original alpha–beta window to be saved, because a cutoff value can be only a bound.
- **Iterative deepening.** The search runs at depths 1 through the chosen target and returns the deepest pass. It promotes the previous pass's best column to the front of the next root's move order. It completes every requested pass. There is no time cutoff.
- **What to show.** Both options have independent checkboxes and start enabled. Leave one on at a time to demonstrate its effect. At Hard, the pass count changes from 1 to 5 with iterative deepening enabled. The board may produce zero cache hits in a shallow search.

## 5. GUI and full game flow

`main.py` builds the Tkinter window. Events on the canvas use the click's horizontal position divided by the cell width, rounded down, to select the column. The keys 1–7 also map to the seven columns. `human_turn()` restricts human input to Gold's turn in Human vs AI before the game is finished.

1. `human_move()` calls `play_piece()` for an allowed click. `play_piece()` applies the rules, updates the last piece, checks for a win or draw, and switches the turn when the game continues.
2. `advance()` redraws the board and updates the status. When the current player is an active AI, it schedules a search after 220 ms.
3. `start_search()` sends a board snapshot, the player and current search options to a single background worker.
4. `collect_search()` polls the result about every 25 ms. When ready, it displays the depth, selected visible column, nodes, cutoffs and milliseconds. It calls `play_piece()` once to apply the result.
5. In AI vs AI the process repeats for both sides until a win, draw or pause. Starting a new match or changing settings resets the board.

**Why use a worker?** A slow search inside the Tkinter event loop would delay painting and input. The worker computes on its snapshot while the UI thread owns the live game. When pausing or resetting, the app cancels the callback and discards the pending result. An already-started search may finish on its isolated board.

## 6. Dataset, benchmark and conclusions

`experiments.py` builds 12 nonterminal positions with seed 344. The positions use 4–7, 12–15 and 20–23 legal drops. If a trial history produces a win on the way to its target length, the generator retries. It records one-based move histories and the next side to move in `results/positions.csv`. Matching input boards, side to move and depth is essential for a fair comparison.

| Setting | Pruning | Move order |
|---|---|---|
| Minimax | Off | Left-first |
| Alpha–Beta left-first | On | Left-first |
| Alpha–Beta center-first | On | Center-first |

The script records 12 × 5 × 3 = 180 runs. For each of the 60 board–depth pairs it checks score agreement and verifies both pruned searches visit at most as many nodes as baseline. It checks selected column equality when both settings use the same ordering.

| Depth | Mean Minimax visits | Mean Alpha–Beta left visits | Mean Alpha–Beta center visits |
|---:|---:|---:|---:|
| 1 | 7.9 | 7.9 | 7.9 |
| 2 | 50.1 | 32.0 | 24.3 |
| 3 | 323.3 | 150.3 | 106.3 |
| 4 | 2,007.2 | 548.5 | 255.0 |
| 5 | 12,814.0 | 2,444.6 | 873.7 |

**Know your metrics**

- **Visited node** One call to the recursive search, including the root, terminal positions and heuristic leaves.
- **Cutoff** One search point where the bounds stop the loop and at least one sibling would otherwise be tried.
- **Immediate children skipped** The number of unvisited siblings at those cutoff points.
- **Total nodes avoided** The corresponding baseline visits minus the pruned visits. This also includes descendants of skipped children.
- **Time** Search milliseconds. On the recorded run, the depth-5 means were about 496.4 ms, 72.1 ms and 24.2 ms.

The depth-5 center-first reduction versus Minimax is `(12,814.0 − 873.7) / 12,814.0 × 100 ≈ 93.2%`. Center-first takes fewer visits than left-first on average, but there are individual exceptions. It helped in 42 of the 60 paired ordering cases, tied in 13 and took more visits in five. Position 3 is a useful exception. Both orders select the winning column 5 at depth five. Left-first visits 687 nodes and center-first visits 872.

Use `trials.csv` to show one comparison and `summary.csv` for the means. `nodes_by_depth.png` has a logarithmic axis and compares node counts. `ordering_effect.png` shows nodes avoided versus baseline. The dataset measures search effort on a small generated sample. Timings vary by machine, and win rate would require a separate study with complete games and balanced starting sides.

### Bonus evaluation

The additional experiment ran 48 trials on the same boards at depth 5. The table only setting averaged 848.8 visits, of which 252.9 were exact cache hits. With both bonuses, all five passes totaled 909.0 visits and 223.6 hits, leaving 685.4 processed nodes. The fixed-depth setting without the table had 873.7 visits and zero hits. All four configurations agreed on the depth-5 root score. Iterative deepening can add work across passes. Compare cache hits and work after a cache miss as well as total visits.

## 7. Testing, fairness and what each member should say

**Tests.** `py -m unittest -v` runs thirteen tests. Five cover gravity, invalid moves, horizontal and vertical wins, both diagonal slopes and a full-board draw. Five cover heuristic behavior, immediate wins for both sides, a forced block, agreement between pruning configurations and caller-board preservation, and terminal input. Three more tests exercise cache hits, iterative passes and terminal boards. The matched experiments check score agreement in 60 baseline cases and 12 bonus cases.

**Manual checks.** Show both game modes, interact with the board using mouse and keys, let an AI reply, and try pausing, resuming and resetting a match. Demonstrate the statistics line. Use the unit tests to prove win and draw cases without needing a full live match.

**Fairness.** The AI decides from the current visible board and legal move rules. Gold always starts, so balance the starting side when comparing actual match wins. The benchmark uses generated move histories. The report documents the use of AI assistance. When asked what you personally did, describe what you reviewed, tested or changed and point to your own commit.

**Realistic extensions.** Test tactical or near-end positions, gather more repeat timings, compare match win rates while alternating the starting side, or give iterative deepening a move deadline.

## 8. Common examiner questions

| Question | Short answer |
|---|---|
| Is this machine learning? | It is rule-based adversarial search. The heuristic is hand written and the positions are used for measurement. |
| How is this different from BFS? | BFS explores by depth. Minimax alternates MAX and MIN values to model an opponent's decisions. |
| What does a negative root score mean? | From the chosen side's current perspective, the explored outcomes favor the opponent under the scoring scheme. |
| What's the difference between the board and the state? | The state must also include whose turn it is. The same board evaluated for different sides can lead to different decisions. |
| Why might the program choose a different column after turning center-first off? | The first move with the best score is preserved. Changing the order can change which tied column is first. |
| Why are there no savings at depth 1? | There are no deeper replies where a bound can cut siblings, so every setting visits the root and legal immediate drops. |
| Why can fewer cutoffs save more nodes? | One cutoff high in the tree can avoid many descendant visits. Counting each cutoff once ignores the size of the subtree it skipped. |
| Why run the benchmark outside the GUI? | It keeps the experiment focused on search work and gives each search exactly the same starting inputs. |
| Why reuse the same rules module? | The interface, tests, synthetic games and AI agree on which moves and terminal outcomes are legal. |
| Is Hard guaranteed to win? | It uses limited lookahead and an approximate heuristic. A later tactic can fall outside its horizon. |

## 9. Demo order and run commands

1. Start the game and play column 4 in Human vs AI. Explain gravity, turns and the last-search line.
2. Show AI vs AI with different difficulty settings, then pause and resume.
3. Trace one real move in `game.py`, one recursive place–search–undo step in `ai.py` and the small four-leaf pruning example.
4. Show the two plots, the 93.2% calculation and an exception where left-first visits fewer nodes.
5. End with one limitation and what your own branch contributes.

```powershell
py main.py
py -m unittest -v
py -m pip install -r requirements.txt
py experiments.py
```

The last two commands regenerate the experiment outputs. The plots and recorded timings are already included for an offline demo. Each personal guide repeats the project overview, then gives that member's function walkthrough and practice questions.

- [Shehzad · Board rules and tests](viva/Shehzad-Mehboob.md)
- [Ahmed · AI search](viva/Ahmed-Raza.md)
- [Rafiullah · GUI and integration](viva/Rafiullah.md)
- [Roman · Experiments and report](viva/Roman-Fatima.md)
