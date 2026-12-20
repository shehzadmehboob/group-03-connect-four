"""Bonus benchmark: iterative deepening with and without a transposition table.

Uses the same twelve generated positions as experiments.py and leaves that
benchmark's files untouched. Only node counts are recorded: they are
deterministic, so anyone can reproduce the exact numbers on any machine.
"""

from statistics import mean, median

from ai import choose_move, choose_move_deepening
from experiments import OUTPUT, generate_positions, write_csv

DEPTHS = range(1, 9)
SETTINGS = [
    "Alpha-Beta center first",
    "Deepening, no table",
    "Deepening + table",
]


def run_bonus(positions):
    trials = []
    for position_id, (board, player, _) in enumerate(positions, start=1):
        for depth in DEPTHS:
            plain = choose_move(board, player, depth)
            no_table = choose_move_deepening(board, player, depth, use_table=False)
            table = choose_move_deepening(board, player, depth)
            # Every setting must reach the same root value as plain Alpha-Beta (= Minimax).
            if not plain.score == no_table.score == table.score:
                raise AssertionError(f"Score mismatch at position {position_id}, depth {depth}")
            for name, result in zip(SETTINGS, (plain, no_table, table)):
                deepening = name != SETTINGS[0]
                trials.append({
                    "position": position_id,
                    "depth": depth,
                    "setting": name,
                    "move": result.column + 1,
                    "score": result.score,
                    "nodes": result.nodes,
                    "final_iteration_nodes": result.nodes_per_depth[-1] if deepening else result.nodes,
                    "table_hits": result.table_hits if deepening else 0,
                    "table_size": result.table_size if deepening else 0,
                    "nodes_saved_vs_alpha_beta": plain.nodes - result.nodes,
                })
    return trials


def summarize(trials):
    summary = []
    for depth in DEPTHS:
        for name in SETTINGS:
            group = [row for row in trials if row["depth"] == depth and row["setting"] == name]
            plain = [row for row in trials if row["depth"] == depth and row["setting"] == SETTINGS[0]]
            summary.append({
                "depth": depth,
                "setting": name,
                "mean_nodes": round(mean(row["nodes"] for row in group), 1),
                "median_nodes": median(row["nodes"] for row in group),
                "mean_final_iteration_nodes": round(mean(row["final_iteration_nodes"] for row in group), 1),
                "mean_table_hits": round(mean(row["table_hits"] for row in group), 1),
                "boards_fewer_nodes_than_alpha_beta": sum(
                    row["nodes"] < base["nodes"] for row, base in zip(group, plain)),
            })
    return summary


def make_plot(summary):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    figure, ax = plt.subplots(figsize=(6.1, 3.45), layout="constrained")
    for name, color, marker, style in zip(SETTINGS, ("#067c71", "#8a8a8a", "#7a3e9d"),
                                          ("^", "D", "o"), (":", "--", "-")):
        rows = [row for row in summary if row["setting"] == name]
        ax.plot(DEPTHS, [row["mean_nodes"] for row in rows], label=name, color=color,
                marker=marker, linestyle=style, linewidth=1.8)
    ax.set_xlabel("Search depth (plies)")
    ax.set_ylabel("Mean nodes explored (log scale)")
    ax.set_xticks(list(DEPTHS))
    ax.set_yscale("log")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper left", frameon=False)
    figure.savefig(OUTPUT / "deepening_nodes.png", dpi=200)
    figure.savefig(OUTPUT / "deepening_nodes.pdf")
    plt.close(figure)


def main():
    OUTPUT.mkdir(exist_ok=True)
    trials = run_bonus(generate_positions())
    summary = summarize(trials)
    write_csv(OUTPUT / "deepening_trials.csv", trials)
    write_csv(OUTPUT / "deepening_summary.csv", summary)
    make_plot(summary)
    print(f"Saved {len(trials)} bonus trials, the summary and the plot in {OUTPUT}")


if __name__ == "__main__":
    main()
