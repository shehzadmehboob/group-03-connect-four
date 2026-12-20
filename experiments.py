"""Generate the board dataset and compare search on identical positions."""

import csv
from pathlib import Path
from random import Random
from statistics import mean

from ai import choose_move
from game import GOLD, drop_piece, line_through, new_board, other_player, valid_columns

OUTPUT = Path(__file__).resolve().parent / "results"
DEPTHS = range(1, 6)
SEED = 344
POSITION_LENGTHS = (4, 5, 6, 7, 12, 13, 14, 15, 20, 21, 22, 23)
SETTINGS = [
    ("Minimax", False, False),
    ("Alpha-Beta left first", True, False),
    ("Alpha-Beta center first", True, True),
]
BONUS_SETTINGS = [
    ("Fixed depth", False, False),
    ("Table only", True, False),
    ("Iterative only", False, True),
    ("Both bonuses", True, True),
]


def generate_positions():
    rng = Random(SEED)
    positions = []
    for length in POSITION_LENGTHS:
        # Regenerate a history if someone wins before it reaches the target.
        while True:
            board = new_board()
            player = GOLD
            moves = []
            for _ in range(length):
                col = rng.choice(valid_columns(board))
                row = drop_piece(board, col, player)
                if line_through(board, row, col):
                    break
                moves.append(col + 1)
                player = other_player(player)
            if len(moves) == length:
                positions.append((board, player, moves))
                break
    return positions


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run_experiments(positions):
    trials = []
    for position_id, (board, player, _) in enumerate(positions, start=1):
        for depth in DEPTHS:
            baseline = None
            for name, prune, center_first in SETTINGS:
                result = choose_move(board, player, depth, prune, center_first)
                if name == "Minimax":
                    baseline = result
                else:
                    # Same move ordering also preserves the first optimal move on a tie.
                    if result.score != baseline.score or result.nodes > baseline.nodes:
                        raise AssertionError(f"Search mismatch at position {position_id}, depth {depth}")
                    if not center_first and result.column != baseline.column:
                        raise AssertionError(f"Tie-break mismatch at position {position_id}, depth {depth}")
                trials.append({
                    "position": position_id,
                    "depth": depth,
                    "setting": name,
                    "move": result.column + 1,
                    "score": result.score,
                    "nodes": result.nodes,
                    "cutoffs": result.cutoffs,
                    "skipped_children": result.skipped_children,
                    "nodes_saved": baseline.nodes - result.nodes,
                    "time_ms": round(result.milliseconds, 3),
                })
    return trials


def summarize(trials):
    summary = []
    for depth in DEPTHS:
        for name, _, _ in SETTINGS:
            group = [row for row in trials if row["depth"] == depth and row["setting"] == name]
            summary.append({
                "depth": depth,
                "setting": name,
                **{f"mean_{metric}": round(mean(row[metric] for row in group), 3)
                   for metric in ("nodes", "cutoffs", "skipped_children", "nodes_saved", "time_ms")},
            })
    return summary


def run_bonus_experiments(positions):
    """Compare both bonuses independently at the Hard setting."""
    trials = []
    depth = max(DEPTHS)
    for position, (board, player, _) in enumerate(positions, start=1):
        baseline_score = None
        for name, use_table, iterative in BONUS_SETTINGS:
            result = choose_move(board, player, depth, use_table=use_table, iterative=iterative)
            if baseline_score is None:
                baseline_score = result.score
            elif result.score != baseline_score:
                raise AssertionError(f"Bonus score mismatch on position {position}")
            trials.append({
                "position": position,
                "setting": name,
                "depth": depth,
                "move": result.column + 1,
                "score": result.score,
                "passes": result.passes,
                "nodes": result.nodes,
                "cache_hits": result.cache_hits,
                "positions_searched": result.nodes - result.cache_hits,
                "time_ms": round(result.milliseconds, 3),
            })
    return trials


def make_plots(summary):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    for metric, stem, ylabel, settings in [
        ("mean_nodes", "nodes_by_depth", "Mean nodes explored (log scale)", SETTINGS),
        ("mean_nodes_saved", "ordering_effect", "Mean nodes avoided vs. Minimax", SETTINGS[1:]),
    ]:
        figure, ax = plt.subplots(figsize=(6.1, 3.45), layout="constrained")
        for (name, _, _), color, marker, style in zip(
            settings, ("#344c79", "#ab4d24", "#067c71") if len(settings) == 3 else ("#ab4d24", "#067c71"),
            ("o", "s", "^") if len(settings) == 3 else ("s", "^"), ("-", "--", ":"),
        ):
            rows = [row for row in summary if row["setting"] == name]
            ax.plot(DEPTHS, [row[metric] for row in rows], label=name, color=color,
                    marker=marker, linestyle=style, linewidth=1.8)
        ax.set_xlabel("Search depth (plies)")
        ax.set_ylabel(ylabel)
        ax.set_xticks(list(DEPTHS))
        if metric == "mean_nodes":
            ax.set_yscale("log")
        else:
            ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=0.25)
        ax.legend(loc="upper left", frameon=False)
        figure.savefig(OUTPUT / (stem + ".png"), dpi=200)
        figure.savefig(OUTPUT / (stem + ".pdf"))
        plt.close(figure)


def main():
    OUTPUT.mkdir(exist_ok=True)
    positions = generate_positions()
    trials = run_experiments(positions)
    summary = summarize(trials)
    write_csv(OUTPUT / "positions.csv", [
        {"position": index, "ply": len(moves), "side_to_move": player,
         "move_history_1_based": " ".join(map(str, moves))}
        for index, (_, player, moves) in enumerate(positions, start=1)
    ])
    write_csv(OUTPUT / "trials.csv", trials)
    write_csv(OUTPUT / "summary.csv", summary)
    bonus = run_bonus_experiments(positions)
    write_csv(OUTPUT / "bonus_trials.csv", bonus)
    make_plots(summary)
    print(f"Saved {len(trials)} baseline trials, {len(bonus)} bonus trials and plots in {OUTPUT}")


if __name__ == "__main__":
    main()
