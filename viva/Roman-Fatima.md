# Roman Fatima · Experiments and IEEE report

**Branch** `roman-evaluation-report`  
**Main files** `experiments.py`, `requirements.txt`, `results/`, `report/`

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
