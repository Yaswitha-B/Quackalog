import re
import tkinter as tk

from quackalog.duck.config import ACCENT, ACCENT_INK, BORDER, SURFACE_RAISED, TEXT, TEXT_FONT
from quackalog.duck.window import float_on_top

TYPED_MENTION = re.compile(r"@(\S*)$")
MAX_ROWS = 6


def matching(names, start):
    return [name for name in names if name.lower().startswith(start.lower())]


# The list under the typing box while an @name is being typed. It never takes the
# keyboard: the arrows, Enter, Tab and Escape are caught on the entry instead.
class MentionList:
    def __init__(self, entry, get_names):
        self.entry = entry
        self.get_names = get_names
        self.window = tk.Toplevel(entry)
        float_on_top(self.window)
        self.rows = tk.Listbox(self.window, bg=SURFACE_RAISED, fg=TEXT, font=TEXT_FONT, relief="flat",
                               selectbackground=ACCENT, selectforeground=ACCENT_INK, highlightthickness=1,
                               highlightbackground=BORDER, activestyle="none", takefocus=False, exportselection=False)
        self.rows.pack()
        self.hide()
        self.bind_keys()

    def bind_keys(self):
        self.entry.bind("<KeyRelease>", self.on_typed)
        self.entry.bind("<ButtonRelease-1>", self.on_typed)
        self.entry.winfo_toplevel().bind("<Unmap>", lambda event: self.hide())
        self.entry.bind("<Down>", lambda event: self.when_open(self.move, 1))
        self.entry.bind("<Up>", lambda event: self.when_open(self.move, -1))
        self.entry.bind("<Return>", lambda event: self.when_open(self.pick))
        self.entry.bind("<Tab>", lambda event: self.when_open(self.pick))
        self.entry.bind("<Escape>", lambda event: self.when_open(self.hide))
        self.rows.bind("<ButtonRelease-1>", lambda event: self.pick())

    def is_open(self):
        return self.window.state() == "normal"

    # "break" stops the key's usual job, such as a new line for Enter.
    def when_open(self, work, *details):
        if self.is_open():
            work(*details)
            return "break"

    def hide(self):
        self.window.withdraw()

    def typed_start(self):
        found = TYPED_MENTION.search(self.entry.get("insert linestart", "insert"))
        return found and found[1]

    def on_typed(self, event):
        if event.keysym in {"Up", "Down", "Return", "Tab", "Escape"}:
            return
        start = self.typed_start()
        names = matching(self.get_names(), start) if start is not None else []
        self.show(names) if names else self.hide()

    def show(self, names):
        self.rows.delete(0, "end")
        self.rows.insert("end", *names)
        self.rows.config(height=min(len(names), MAX_ROWS))
        self.select(0)
        x, y, _, height = self.entry.bbox("insert")
        self.window.geometry(f"+{self.entry.winfo_rootx() + x}+{self.entry.winfo_rooty() + y + height}")
        self.window.deiconify()
        self.window.lift()

    def select(self, row):
        self.rows.selection_clear(0, "end")
        self.rows.selection_set(row)
        self.rows.see(row)

    def move(self, step):
        self.select((self.rows.curselection()[0] + step) % self.rows.size())

    def pick(self):
        name = self.rows.get(self.rows.curselection()[0])
        self.entry.delete(f"insert-{len(self.typed_start())}c", "insert")
        self.entry.insert("insert", f"{name} ")
        self.hide()
        self.entry.focus_force()
