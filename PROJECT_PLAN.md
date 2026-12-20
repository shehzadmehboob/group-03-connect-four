# Group 3 project plan

**Course** CS-344L Artificial Intelligence Lab, Air University Islamabad

**Problem** Build a complete 6 × 7 four-in-a-row game and measure how much Alpha–Beta pruning and center-first move ordering reduce the work of depth-limited Minimax.

## Work and acceptance checks

| Phase | Work | Evidence |
|---|---|---|
| Proposal | Define the rules, search baseline, evaluation function, generated position dataset, and roles | This plan and the dataset protocol in the report |
| Core implementation | Implement gravity, legal moves, four winning directions, draws, Minimax and Alpha–Beta | `game.py`, `ai.py`, and automated tests |
| Demo | Build the two game modes, three depths, keyboard input, reset and AI match controls | `main.py` and the GUI image in the report |
| Experiments | Replay 12 generated boards and run three settings at depths 1–5 | Reproducible script, 180 trials, comparison tables and two plots |
| Bonus | Iterative deepening with a transposition table, checked against Minimax and measured at depths 1–8 | `choose_move_deepening`, six tests, `bonus_experiment.py`, 288 trials and one plot |
| Report and viva | Compile the IEEE report, include ethics and AI-use disclosure, and rehearse from the viva guide | LaTeX source, report PDF, and viva guide |
| Group submission | Confirm actual contributions, publish the single GitHub repository, record each member’s real commits, and submit the link and ZIP | Group-owned GitHub history and the submission portal |

## Proposed responsibilities and viva practice

| Member | Roll number | Proposed responsibility and review task |
|---|---:|---|
| Shehzad Mehboob | 241893 | Explain the board rules and add or review a game-rule test |
| Ahmed Raza | 241923 | Trace Minimax and Alpha–Beta, and add or review a tactical search test |
| Rafiullah | 241926 | Test both GUI modes and document a repeatable demo sequence |
| Roman Fatima | 241878 | Replay the benchmark, check the plots and revise the written interpretation |

These are work assignments. Each member should record the review or change they actually complete and revise the report’s contributions section to match the GitHub history. Everyone should be able to trace one move from GUI input through game state, search and output.

The course brief lists 21 December 2026 as the due date. The group handles the actual submission and any proposal or progress-review meetings with the instructor.
