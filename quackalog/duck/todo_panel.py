import tkinter as tk

from quackalog.duck.config import (ACCENT, ACCENT_INK, BORDER, HINT_FONT, MUTED, SURFACE, SURFACE_RAISED, TEXT,
                                   TEXT_FONT)
from quackalog.team.todos import SELF, is_mine

TITLE = "To-dos"
EMPTY = "No to-dos yet. Quack!"
SIZE = "420x460"
WRAP = 350
REFRESH_MS = 1000

# How each saved status reads in the panel.
STATUS_LABELS = {"open": "not started", "in progress": "in progress", "stuck": "stuck", "done": "done",
                 "rejected": "rejected"}
CLOSED = {"done", "rejected"}


def shown_name(name):
    return "me" if name == SELF else name


def who_line(todo):
    return f"For {shown_name(todo['to_name'])}, from {shown_name(todo['name'])}"


def closed_last(todos):
    return sorted(todos, key=lambda todo: todo["status"] in CLOSED)


def make_scroll_area(window):
    canvas = tk.Canvas(window, bg=SURFACE, highlightthickness=0)
    bar = tk.Scrollbar(window, command=canvas.yview)
    rows = tk.Frame(canvas, bg=SURFACE)
    item = canvas.create_window(0, 0, window=rows, anchor="nw")
    canvas.config(yscrollcommand=bar.set)
    bar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    canvas.bind("<Configure>", lambda event: canvas.itemconfig(item, width=event.width))
    rows.bind("<Configure>", lambda event: canvas.config(scrollregion=canvas.bbox("all")))
    window.bind("<MouseWheel>", lambda event: canvas.yview_scroll(-event.delta // 120, "units"))
    return rows


# The list of to-dos in its own window. It reads them again every second, so a
# status that comes in from a teammate's duck shows up while the panel is open.
class TodoPanel:
    def __init__(self, root, read_todos, on_status):
        self.read_todos = read_todos
        self.on_status = on_status
        self.shown = None
        self.root = root
        self.window = tk.Toplevel(root, bg=SURFACE)
        self.window.title(TITLE)
        self.window.geometry(SIZE)
        self.window.attributes("-topmost", True)
        self.rows = make_scroll_area(self.window)
        self.refresh()

    def is_open(self):
        return self.window.winfo_exists()

    def lift(self):
        self.window.lift()

    def refresh(self):
        if not self.is_open():
            return
        todos = closed_last(self.read_todos())
        if todos != self.shown:
            self.draw(todos)
        self.root.after(REFRESH_MS, self.refresh)

    def draw(self, todos):
        self.shown = todos
        for child in self.rows.winfo_children():
            child.destroy()
        for todo in todos:
            self.draw_row(todo)
        if not todos:
            self.label(self.rows, EMPTY, TEXT_FONT, MUTED).pack(padx=16, pady=16)

    def label(self, parent, text, font, colour):
        return tk.Label(parent, text=text, font=font, fg=colour, bg=SURFACE, justify="left", anchor="w",
                        wraplength=WRAP)

    def draw_row(self, todo):
        row = tk.Frame(self.rows, bg=SURFACE)
        row.pack(fill="x", padx=12, pady=(10, 0))
        self.draw_checkbox(row, todo)
        details = tk.Frame(row, bg=SURFACE)
        details.pack(side="left", fill="x", expand=True)
        self.label(details, todo["title"], TEXT_FONT, MUTED if todo["status"] in CLOSED else TEXT).pack(fill="x")
        self.label(details, who_line(todo), HINT_FONT, MUTED).pack(side="left")
        self.draw_status(details, todo)
        tk.Frame(self.rows, bg=BORDER, height=1).pack(fill="x", padx=12, pady=(10, 0))

    # Only the person doing the task changes it; the giver watches.
    def state_of(self, todo):
        return "normal" if is_mine(todo) else "disabled"

    def draw_checkbox(self, row, todo):
        is_done = todo["status"] == "done"
        box = tk.Label(row, text="\u2611" if is_done else "\u2610", font=("Segoe UI Symbol", 14), bg=SURFACE,
                       fg=ACCENT if is_done else TEXT, state=self.state_of(todo), disabledforeground=MUTED)
        box.pack(side="left", anchor="n", padx=(0, 8))
        if is_mine(todo):
            box.config(cursor="hand2")
            box.bind("<Button-1>", lambda event: self.on_status(todo, "open" if is_done else "done"))

    def draw_status(self, parent, todo):
        button = tk.Menubutton(parent, text=STATUS_LABELS[todo["status"]], font=HINT_FONT, bg=SURFACE_RAISED, fg=TEXT,
                               activebackground=ACCENT, activeforeground=ACCENT_INK, disabledforeground=TEXT,
                               relief="flat", padx=8, pady=2, state=self.state_of(todo))
        menu = tk.Menu(button, tearoff=False, bg=SURFACE, fg=TEXT, activebackground=ACCENT,
                       activeforeground=ACCENT_INK)
        for status, text in STATUS_LABELS.items():
            menu.add_command(label=text, command=lambda status=status: self.on_status(todo, status))
        button.config(menu=menu)
        button.pack(side="right")
