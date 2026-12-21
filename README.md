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
- **Transposition table** reuses exact results for repeated positions. **Iterative deepening** searches from depth 1 to the chosen depth and tries the previous best column first on the next pass. Both start enabled. Turn them off for a single search without caching. The last AI move also shows cache hits and the number of passes.
- **New game** clears the board. A white outline highlights the winning pieces.

## Verify and reproduce

```powershell
py -m unittest -v
py -m pip install -r requirements.txt
py experiments.py
```

Run the tests with standard Python. Install Matplotlib only if you want to regenerate the plots. The supplied results are already in `results/`. The benchmark uses 12 legal nonterminal positions generated with seed 344, three search settings, and depths 1–5. The node counts are deterministic under the supplied setup. Elapsed times vary by machine and workload.

The bonus comparison adds 48 trials at depth 5 with four configurations of Alpha–Beta. See `results/bonus_trials.csv` for total visits, cache hits, processed nodes, passes and time.

| File | Purpose |
|---|---|
| `game.py` | Board, legal moves, gravity, win lines, draws |
| `ai.py` | Evaluation, recursive Minimax, optional pruning and search counts |
| `test_game.py`, `test_ai.py` | Board-rules and search tests |
| `main.py` | Tkinter game and AI-turn controls |
| `experiments.py` | Dataset generator, paired benchmark, plot generation |
| `results/positions.csv` | Reproducible move histories with columns numbered 1–7 |
| `results/trials.csv`, `results/summary.csv` | Search runs and mean values per depth and setting |
| `results/nodes_by_depth.png`, `results/ordering_effect.png` | Evaluation plots |
| `report/Group_03_Report.tex`, `report/Group_03_Report.pdf` | Editable IEEE report and compiled copy |
| `PROJECT_PLAN.md`, `VIVA_GUIDE.md`, `viva/` | Plan, shared viva guide and four member guides |

## Rebuild the report

With a LaTeX distribution that includes IEEEtran, run `pdflatex Group_03_Report.tex` twice from inside `report/`. Tectonic can also build the source with `tectonic Group_03_Report.tex`. Keep `results/` next to `report/` since the report uses the generated plots.

## GitHub submission

The final project is on the main branch of the private [Group 3 repository](https://github.com/shehzadmehboob/group-03-connect-four). The course brief requests the repository link, a ZIP of the final source and an IEEE conference report prepared in LaTeX. The [compiled report](report/Group_03_Report.pdf) and editable source are in the report folder. The [team workflow](TEAM_WORKFLOW.md) documents the file split and merge order.

## Sources

- Air University, *Artificial Intelligence Lab Semester Projects*, Fall 2026. The Group 03 brief specifies the rules, algorithm and evaluation requirements.
- [Knuth and Moore, An Analysis of Alpha-Beta Pruning](https://doi.org/10.1016/0004-3702(75)90019-3)
- [Victor Allis, A Knowledge-based Approach of Connect-Four](https://tromp.github.io/c4/connect4_thesis.pdf)
- [Python standard library and Tkinter documentation](https://docs.python.org/3/library/) · [Tkinter](https://docs.python.org/3/library/tkinter.html)
- [Matplotlib documentation](https://matplotlib.org/stable/) · [IEEE conference templates](https://conferences.ieeeauthorcenter.ieee.org/write-your-paper/authoring-tools-and-templates/)

The benchmark data come from `generate_positions()` in this project. The report declares the use of OpenAI Codex for implementation, evaluation assistance, and writing.
