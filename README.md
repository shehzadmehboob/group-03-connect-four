# Connect Four with an Alpha–Beta AI Agent

Group 03 · CS-344L Artificial Intelligence Lab · Air University Islamabad

Shehzad Mehboob (241893), Ahmed Raza (241923), Rafiullah (241926), and Roman Fatima (241878)

## Play on Windows

1. Extract the ZIP and open the extracted project folder in PowerShell or the VS Code terminal.
2. Install Python 3.10 or newer with Tcl/Tk support if needed. On Windows, the standard Python installer includes Tcl/Tk. The game needs only the Python standard library.
3. Run:

   ```powershell
   py main.py
   ```

   Use `python main.py` if your system uses `python` to start Python. If the Tk window fails to open, run `py -m tkinter` to check the installation.

### Controls

- In **Human vs AI**, you play Gold and go first. Click a column or press **1–7**. The Teal AI replies.
- In **AI vs AI**, choose a difficulty for each color and click **Play AI match**. You can pause and resume the match.
- **Easy**, **Medium** and **Hard** search **2**, **4** and **5** plies respectively. One ply is one move by one player.
- Choose **Minimax** or **Alpha-Beta** and use **Center columns first** to change move order. Settings changes start a fresh board. The last move shows the AI’s depth, chosen column, explored nodes, cutoffs and elapsed time.
- **New game** clears the board. A white outline highlights the winning pieces.

## Verify and reproduce

```powershell
py -m unittest -v
py -m pip install -r requirements.txt
py experiments.py
py bonus_experiment.py
```

Run the tests with standard Python. Install Matplotlib only if you want to regenerate the plots. The supplied results are already in `results/`. The benchmark uses 12 legal nonterminal positions generated with seed 344, three search settings, and depths 1–5. The node counts are deterministic under the supplied setup. Elapsed times vary by machine and workload.

| File | Purpose |
|---|---|
| `game.py` | Board, legal moves, gravity, win lines, draws |
| `ai.py` | Evaluation, recursive Minimax, optional pruning and search counts |
| `test_game.py`, `test_ai.py` | Board-rules and search tests |
| `main.py` | Tkinter game and AI-turn controls |
| `experiments.py` | Dataset generator, paired benchmark, plot generation |
| `bonus_experiment.py` | Bonus benchmark: iterative deepening with and without the transposition table, depths 1–8 |
| `results/positions.csv` | Reproducible move histories with columns numbered 1–7 |
| `results/trials.csv`, `results/summary.csv` | Search runs and mean values per depth and setting |
| `results/nodes_by_depth.png`, `results/ordering_effect.png` | Evaluation plots |
| `results/deepening_trials.csv`, `results/deepening_summary.csv`, `results/deepening_nodes.png` | Bonus results and plot |
| `report/Group_03_Report.tex`, `report/Group_03_Report.pdf` | Editable IEEE report and compiled copy |
| `PROJECT_PLAN.md`, `VIVA_GUIDE.md`, `viva/` | Plan, shared viva guide and four member guides |

## Bonus: iterative deepening with a transposition table

`choose_move_deepening` in `ai.py` searches depth 1, 2, … up to the limit with Alpha–Beta and keeps a transposition table keyed by Zobrist hashing. It returns the same root score as Minimax and, on the twelve benchmark boards, visited 67.1% fewer nodes than center-first Alpha–Beta at depth 8. The GUI and `experiments.py` use the original `choose_move`, so their results are unchanged. Try it from Python:

```python
from ai import choose_move_deepening
from test_game import replay
print(choose_move_deepening(replay([4, 3, 4, 5]), 1, 6))
```

## Rebuild the report

With a LaTeX distribution that includes IEEEtran, run `pdflatex Group_03_Report.tex` twice from inside `report/`. Tectonic can also build the source with `tectonic Group_03_Report.tex`. Keep `results/` next to `report/` since the report uses the generated plots.

## GitHub submission

Each member has an assigned branch in the private [Group 3 repository](https://github.com/shehzadmehboob/group-03-connect-four). Follow [TEAM_WORKFLOW.md](TEAM_WORKFLOW.md) for the file split, commits, pull requests and merge order.

## Sources

- Air University, *Artificial Intelligence Lab Semester Projects*, Fall 2026. The Group 03 brief specifies the rules, algorithm and evaluation requirements.
- [Knuth and Moore, An Analysis of Alpha-Beta Pruning](https://doi.org/10.1016/0004-3702(75)90019-3)
- Zobrist, A New Hashing Method with Application for Game Playing (1970); Slate and Atkin, CHESS 4.5 (1977); Schaeffer, The History Heuristic (1989). Full references are in the report.
- [Victor Allis, A Knowledge-based Approach of Connect-Four](https://tromp.github.io/c4/connect4_thesis.pdf)
- [Python standard library and Tkinter documentation](https://docs.python.org/3/library/) · [Tkinter](https://docs.python.org/3/library/tkinter.html)
- [Matplotlib documentation](https://matplotlib.org/stable/) · [IEEE conference templates](https://conferences.ieeeauthorcenter.ieee.org/write-your-paper/authoring-tools-and-templates/)

The benchmark data come from `generate_positions()` in this project. The report declares the use of OpenAI Codex for implementation, evaluation assistance, and writing, and of Anthropic's Claude for the project review, the bonus search and report revisions.
