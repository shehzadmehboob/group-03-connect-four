# Roman Fatima · Experiments and IEEE report

**Branch** `roman-evaluation-report`  
**Main files** `experiments.py`, `bonus_experiment.py`, `requirements.txt`, `results/`, `report/`

## One-minute explanation

“We used seed 344 to generate 12 legal unfinished boards. Every board was searched at depths one through five using Minimax, left-first Alpha–Beta and center-first Alpha–Beta. That produced 180 runs on matched inputs. At depth five the mean counts were 12,814, 2,444.6 and 873.7. All settings agreed on the root score in all 60 board–depth comparisons.”

| Likely question | Answer |
|---|---|
| Why match boards and depths? | Holding the position and depth fixed lets us compare search work without changing the underlying decision. |
| Where did the positions come from? | The program chose legal columns with a seeded generator and kept only histories that reached the target length without a win. |
| What is one visited node? | One call to the recursive search, including the root and any terminal or depth-limit leaf. |
| Why can cutoff counts and nodes saved move in opposite directions? | A cutoff may skip an entire subtree. The direct counter records immediate children, while Minimax minus Alpha–Beta visits includes their descendants. |
| How did you get 93.2%? | Divide the difference between the Minimax mean 12,814 and the centered mean 873.7 by 12,814, then multiply by 100. |
| Did center-first win every comparison? | It visited fewer nodes in 42 of the 60 paired order comparisons, tied in 13 and visited more in five. |
| What limits the result? | Twelve generated boards measure search effort on this sample. Timings depend on the machine and the experiment does not measure win rates. |

## Demo

With the rules and AI files available, run `py -m pip install -r requirements.txt` followed by `py experiments.py`. Show `results/summary.csv` and both plots. Explain Position 3 as a counterexample to center-first always searching less. Show the report's AI-use disclosure and explain that the search receives only the visible board and current turn.

## Bonus benchmark

“`bonus_experiment.py` uses the same 12 boards at depths 1 to 8 and compares three searches: center-first Alpha–Beta, iterative deepening without a table, and iterative deepening with the transposition table. That is 288 runs. The script checks that all three give the same root score and stops if they don't. At depth 8 the mean nodes were 18,788.8, 30,070.9 and 6,172.6, so the table version visited 67.1% fewer nodes than Alpha–Beta.”

| Likely question | Answer |
|---|---|
| Why does deepening without the table cost more? | It repeats every shallower search before the last one, about 30–60% extra here. Without the table nothing is learned from those repeats. |
| Where does the saving come from? | Mostly the final round. At depth 8 it visited 2,997.3 nodes on average, 84.0% fewer than Alpha–Beta, because the best moves found at depth 7 are tried first and cause early cutoffs. The table also returned stored values 483.4 times per search. |
| Is it better on every board? | No. At depth 2 it used more nodes on 8 of 12 boards, because the extra rounds cost more than they save. At depths 7 and 8 it was better on 10 of 12. |
| Why no timing table for the bonus? | Node counts are exact and give the same numbers on any computer. Timings depend on the machine, so the bonus reports nodes only. |
| Did the chosen column ever change? | Once in 96 board–depth pairs: board 4 at depth 8, where columns 3 and 4 tie at −13. The score was the same. |
| How did you calculate 67.1%? | (18,788.8 − 6,172.6) ÷ 18,788.8 × 100. |

**Bonus demo:** run `py bonus_experiment.py` and show `results/deepening_summary.csv` and `results/deepening_nodes.png`. The node counts come out exactly the same every time.
