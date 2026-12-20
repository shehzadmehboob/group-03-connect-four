# Group 3 GitHub workflow

Use the private [Group 3 Connect Four repository](https://github.com/shehzadmehboob/group-03-connect-four). GitHub's starter README is the common starting point for all four branches.

| Member | Branch | Files to contribute |
|---|---|---|
| Shehzad Mehboob | `shehzad-game-rules` | `game.py`, `test_game.py`, personal viva guide |
| Ahmed Raza | `ahmed-ai-search` | `ai.py`, `test_ai.py`, personal viva guide |
| Rafiullah | `rafiullah-gui` | `main.py`, `.gitignore`, personal viva guide |
| Roman Fatima | `roman-evaluation-report` | `experiments.py`, `requirements.txt`, `results/`, `report/`, team documents, personal viva guide |

## Give teammates access

Shehzad can add Ahmed, Rafiullah and Roman by their exact GitHub usernames from the repository's [Collaborators settings](https://github.com/shehzadmehboob/group-03-connect-four/settings/access). Each teammate accepts their own invitation. Share the matching ZIP with each person.

## Push your own part

1. Extract your ZIP. Open its `START_HERE.md` for your assigned branch, files and commands.
2. Clone the private repository using your own GitHub account, switch to the named branch, and copy the contents of the ZIP's `files/` folder into the clone. Keep the paths inside `files/`. If both contain a README, Roman's project README replaces the starter README.
3. Review the code, perform the check in your guide, and make any needed changes. Use your own Git identity and an email associated with your GitHub account. Commit the assigned files and push to your own branch using the commands in your packet.
4. Open a pull request with `main` as the base and your assigned branch as the compare branch. Include what you worked on and what you tested.

## Merge and verify

Review all four pull requests. Merge the board rules first, then AI, GUI, and evaluation/report. Use **Create a merge commit** to preserve member commits in the main branch history. The board tests work on the rules branch alone. The AI tests depend on the rules files, the GUI depends on rules and AI, and the experiment also uses rules and AI. Before integration, you can use the complete local project copy to test those dependencies.

After all merges, pull the updated main branch and run:

```powershell
git switch main
git pull --ff-only origin main
py -m unittest -v
py main.py
```

Check both game modes. Use the PRs and commits to replace the proposed contributions in the report with the actual work. Rebuild the PDF if contributions change, then prepare the course submission from the merged project.
