import tkinter as tk

from quackalog.duck.config import (ACCENT, ACCENT_INK, BORDER, CHECKBOX_FONT, HINT_FONT, INPUT_BG, MUTED, SURFACE,
                                   SURFACE_RAISED, TEXT, TEXT_FONT, TODO_PANEL_SIZE, TODO_REFRESH_MS, TODO_WRAP)
from quackalog.duck.dialogue import make_button
from quackalog.duck.menu import make_menu
from quackalog.team.todos import SELF, STATUS_LABELS, UNFINISHED, is_mine

TITLE = "To-dos"
EMPTY = "No to-dos yet. Add one below. Quack!"
CLOSED = set(STATUS_LABELS) - UNFINISHED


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
    def __init__(self, root, read_todos, on_status, on_add, on_clear):
        self.read_todos = read_todos
        self.on_status = on_status
        self.on_add = on_add
        self.on_clear = on_clear
        self.shown = None
        self.root = root
        self.window = tk.Toplevel(root, bg=SURFACE)
        self.window.title(TITLE)
        self.window.geometry(TODO_PANEL_SIZE)
        self.window.attributes("-topmost", True)
        self.draw_footer()
        self.rows = make_scroll_area(self.window)
        self.refresh()

    # Packed before the list, so it keeps its place at the bottom.
    def draw_footer(self):
        footer = tk.Frame(self.window, bg=SURFACE)
        footer.pack(side="bottom", fill="x", padx=12, pady=12)
        make_button(footer, "Clear finished", self.clear, False)
        make_button(footer, "Add", self.add, True)
        self.entry = tk.Entry(footer, font=TEXT_FONT, bg=INPUT_BG, fg=TEXT, insertbackground=TEXT, relief="flat")
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Return>", lambda event: self.add())

    def add(self):
        title = self.entry.get().strip()
        if title:
            self.on_add(title)
            self.entry.delete(0, "end")
            self.show_latest()

    def clear(self):
        self.on_clear()
        self.show_latest()

    def is_open(self):
        return self.window.winfo_exists()

    def lift(self):
        self.window.lift()

    def refresh(self):
        if self.is_open():
            self.show_latest()
            self.root.after(TODO_REFRESH_MS, self.refresh)

    def show_latest(self):
        todos = closed_last(self.read_todos())
        if todos != self.shown:
            self.draw(todos)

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
                        wraplength=TODO_WRAP)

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
        box = tk.Label(row, text="\u2611" if is_done else "\u2610", font=CHECKBOX_FONT, bg=SURFACE,
                       fg=ACCENT if is_done else TEXT, state=self.state_of(todo), disabledforeground=MUTED)
        box.pack(side="left", anchor="n", padx=(0, 8))
        if is_mine(todo):
            box.config(cursor="hand2")
            box.bind("<Button-1>", lambda event: self.on_status(todo, "open" if is_done else "done"))

    def draw_status(self, parent, todo):
        button = tk.Menubutton(parent, text=STATUS_LABELS[todo["status"]], font=HINT_FONT, bg=SURFACE_RAISED, fg=TEXT,
                               activebackground=ACCENT, activeforeground=ACCENT_INK, disabledforeground=TEXT,
                               relief="flat", padx=8, pady=2, state=self.state_of(todo))
        items = [(text, lambda status=status: self.on_status(todo, status)) for status, text in STATUS_LABELS.items()]
        button.config(menu=make_menu(button, items))
        button.pack(side="right")
