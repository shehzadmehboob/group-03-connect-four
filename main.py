"""Tkinter GUI. Run this file to play."""

import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import ttk

from ai import DIFFICULTIES, choose_move
from game import COLS, GOLD, ROWS, TEAL, drop_piece, line_through
from game import new_board, other_player, valid_columns

BG, PANEL, INK = "#101a26", "#192b3d", "#f3f7fb"
MUTED, BOARD_COLOR = "#afc2d4", "#25445c"
COLORS = {GOLD: "#ffca72", TEAL: "#62e1d1"}
NAMES = {GOLD: "Gold", TEAL: "Teal"}
CELL = 64
HUMAN_MODE, AI_MODE = "Human vs AI", "AI vs AI"
PRUNED, PLAIN = "Alpha-Beta", "Minimax"


class GameApp:
    def __init__(self, root):
        self.root = root
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.pending = None
        self.timer = None
        self.hover = None
        root.title("Connect Four | AI Lab Group 3")
        root.configure(bg=BG, padx=24, pady=18)
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.close)

        self.mode = tk.StringVar(value=HUMAN_MODE)
        self.gold_level = tk.StringVar(value="Easy")
        self.teal_level = tk.StringVar(value="Medium")
        self.algorithm = tk.StringVar(value=PRUNED)
        self.center_first = tk.BooleanVar(value=True)
        self.use_table = tk.BooleanVar(value=True)
        self.iterative = tk.BooleanVar(value=True)
        self.status = tk.StringVar()
        self.last_search = tk.StringVar()

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TButton", padding=(10, 5))
        style.configure("TCheckbutton", background=BG, foreground=INK)
        style.map("TCheckbutton", background=[("active", PANEL)])

        self.label(root, "Connect Four", size=27, bold=True).pack(anchor="w")
        self.label(root, "Drop a piece. Connect four in any direction.",
                   color=MUTED).pack(anchor="w", pady=(0, 14))

        body = tk.Frame(root, bg=BG)
        body.pack()
        self.canvas = tk.Canvas(body, width=COLS * CELL, height=(ROWS + 0.5) * CELL,
                                bg=BG, highlightthickness=0)
        self.canvas.grid(row=0, column=0)
        self.canvas.bind("<Button-1>", lambda event: self.human_move(event.x // CELL))
        self.canvas.bind("<Motion>", self.point_at_column)
        self.canvas.bind("<Leave>", self.clear_hover)
        for col in range(COLS):
            root.bind(str(col + 1), lambda event, c=col: self.key_move(event, c))

        side = tk.Frame(body, bg=BG, width=210)
        side.grid(row=0, column=1, sticky="n", padx=(20, 0))
        self.combo(side, "Game mode", self.mode, (HUMAN_MODE, AI_MODE))
        self.gold_combo = self.combo(side, "Gold AI difficulty", self.gold_level, DIFFICULTIES)
        self.combo(side, "Teal AI difficulty", self.teal_level, DIFFICULTIES)
        self.combo(side, "Search algorithm", self.algorithm, (PRUNED, PLAIN))
        ttk.Checkbutton(side, text="Center columns first", variable=self.center_first,
                        command=self.reset).pack(anchor="w", pady=(7, 0))
        ttk.Checkbutton(side, text="Transposition table", variable=self.use_table,
                        command=self.reset).pack(anchor="w")
        ttk.Checkbutton(side, text="Iterative deepening", variable=self.iterative,
                        command=self.reset).pack(anchor="w", pady=(0, 10))
        ttk.Button(side, text="New game", command=self.reset).pack(fill="x")
        self.pause_button = ttk.Button(side, text="Play AI match", command=self.toggle_pause)
        self.pause_button.pack(fill="x", pady=(6, 0))

        self.label(root, variable=self.status, size=14, bold=True).pack(anchor="w", pady=(10, 3))
        self.label(root, variable=self.last_search, color=MUTED, size=10).pack(anchor="w")
        self.reset()

    def label(self, parent, text="", variable=None, size=11, color=INK, bold=False):
        return tk.Label(parent, text=text, textvariable=variable, bg=BG, fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"), padx=0)

    def combo(self, parent, label, variable, values):
        self.label(parent, label, size=10, color=MUTED).pack(anchor="w", pady=(5, 2))
        combo = ttk.Combobox(parent, textvariable=variable, values=list(values),
                             state="readonly", width=22)
        combo.pack(fill="x")
        combo.bind("<<ComboboxSelected>>", lambda event: self.reset())
        return combo

    def stop_waiting(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        if self.pending is not None:
            self.pending.cancel()
            self.pending = None

    def reset(self):
        self.stop_waiting()
        self.board = new_board()
        self.turn = GOLD
        self.last_piece = None
        self.win = []
        self.finished = False
        self.paused = self.mode.get() == AI_MODE
        self.gold_combo.configure(state="readonly" if self.paused else "disabled")
        self.last_search.set("Last AI move: waiting for the first search")
        self.root.focus_set()
        self.advance()

    def draw(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, CELL / 2, COLS * CELL, (ROWS + 0.5) * CELL,
                                     fill=BOARD_COLOR, outline="")
        legal = valid_columns(self.board)
        for col in range(COLS):
            active = self.human_turn() and col == self.hover and col in legal
            self.canvas.create_text((col + 0.5) * CELL, CELL / 4, text=str(col + 1),
                                    fill=COLORS[GOLD] if active else MUTED,
                                    font=("Segoe UI", 11, "bold"))
            for row in range(ROWS):
                x, y = col * CELL + 7, (row + 0.5) * CELL + 7
                player = self.board[row][col]
                cell = (row, col)
                outline = INK if cell in self.win or cell == self.last_piece else ""
                self.canvas.create_oval(x, y, x + CELL - 14, y + CELL - 14,
                                        fill=COLORS.get(player, PANEL), outline=outline,
                                        width=3 if cell in self.win else 1)
                if player:
                    self.canvas.create_text(x + (CELL - 14) / 2, y + (CELL - 14) / 2,
                                            text="G" if player == GOLD else "T",
                                            fill=BG, font=("Segoe UI", 14, "bold"))

    def point_at_column(self, event):
        col = event.x // CELL
        if col != self.hover:
            self.hover = col
            self.draw()

    def clear_hover(self, event):
        self.hover = None
        self.draw()

    def human_turn(self):
        return not self.finished and self.mode.get() == HUMAN_MODE and self.turn == GOLD

    def key_move(self, event, col):
        if not isinstance(event.widget, ttk.Combobox):
            self.human_move(col)

    def human_move(self, col):
        if self.human_turn() and not self.play_piece(col):
            self.status.set("That column is full. Choose another.")

    def play_piece(self, col):
        row = drop_piece(self.board, col, self.turn)
        if row is None:
            return False
        self.last_piece = (row, col)
        self.win = line_through(self.board, row, col)
        if self.win:
            self.finished = True
            self.status.set(f"{NAMES[self.turn]} wins!")
        elif not valid_columns(self.board):
            self.finished = True
            self.status.set("Draw. The board is full.")
        else:
            self.turn = other_player(self.turn)
        self.advance()
        return True

    def advance(self):
        self.draw()
        ai_match = self.mode.get() == AI_MODE
        self.pause_button.configure(state="normal" if ai_match and not self.finished else "disabled")
        self.pause_button.configure(text="Play AI match" if self.paused else "Pause AI match")
        if self.finished:
            return
        if self.human_turn():
            self.status.set("Your turn · Gold")
        elif self.paused:
            self.status.set(f"AI match paused · {NAMES[self.turn]} to move")
        else:
            self.status.set(f"{NAMES[self.turn]} AI is thinking…")
            self.timer = self.root.after(220, self.start_search)

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.stop_waiting()
        self.advance()

    def start_search(self):
        depth = DIFFICULTIES[self.gold_level.get() if self.turn == GOLD else self.teal_level.get()]
        snapshot = [row[:] for row in self.board]
        self.pending = self.worker.submit(choose_move, snapshot, self.turn, depth,
                                          self.algorithm.get() == PRUNED, self.center_first.get(),
                                          use_table=self.use_table.get(), iterative=self.iterative.get())
        self.timer = self.root.after(25, self.collect_search, depth)

    def collect_search(self, depth):
        if not self.pending.done():
            self.timer = self.root.after(25, self.collect_search, depth)
            return
        self.timer = None
        result = self.pending.result()
        self.pending = None
        self.last_search.set(
            f"{NAMES[self.turn]} · Depth {depth} · Column {result.column + 1} · "
            f"{result.nodes:,} nodes · {result.cutoffs:,} cutoffs · "
            f"{result.cache_hits:,} cache hits · {result.passes} searches · "
            f"{result.milliseconds:.1f} ms"
        )
        self.play_piece(result.column)

    def close(self):
        self.stop_waiting()
        self.worker.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    GameApp(root)
    root.mainloop()
