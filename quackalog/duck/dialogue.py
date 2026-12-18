import tkinter as tk
from dataclasses import dataclass

from quackalog.duck.config import CODE_FONT, DIALOGUE_BG, DIALOGUE_HEIGHT, DIALOGUE_WIDTH, TEXT_FONT
from quackalog.duck.window import float_on_top, place


@dataclass
class Dialogue:
    window: tk.Toplevel
    bubble: tk.Label
    entry: tk.Text


def make_popup(root):
    window = tk.Toplevel(root, bg=DIALOGUE_BG, padx=8, pady=8)
    float_on_top(window)
    window.geometry(f"{DIALOGUE_WIDTH}x{DIALOGUE_HEIGHT}")
    window.withdraw()
    return window


def make_bubble(window):
    bubble = tk.Label(window, text="Quack? Tell me what you're thinking.", bg="white", font=TEXT_FONT,
                      justify="left", anchor="nw", wraplength=DIALOGUE_WIDTH - 30, padx=6, pady=6)
    bubble.pack(fill="x")
    return bubble


def make_entry(window):
    entry = tk.Text(window, height=5, font=CODE_FONT, wrap="word", undo=True)
    entry.pack(fill="both", expand=True, pady=(6, 0))
    return entry


def make_footer(window, bubble):
    footer = tk.Frame(window, bg=DIALOGUE_BG)
    footer.pack(fill="x", side="bottom", pady=(6, 0))
    tk.Label(footer, text="Ctrl+Enter sends · Esc closes", bg=DIALOGUE_BG, font=TEXT_FONT).pack(side="left")
    tk.Button(footer, text="Copy reply", command=lambda: copy_text(window, bubble.cget("text"))).pack(side="right")


def copy_text(widget, text):
    widget.clipboard_clear()
    widget.clipboard_append(text)


def read_entry(entry):
    return entry.get("1.0", "end-1c").strip()


def send(dialogue, on_send):
    text = read_entry(dialogue.entry)
    if text:
        dialogue.bubble.config(text=on_send(text))
        dialogue.entry.delete("1.0", "end")
    return "break"


def make_dialogue(root, on_send):
    window = make_popup(root)
    bubble = make_bubble(window)
    make_footer(window, bubble)
    entry = make_entry(window)
    dialogue = Dialogue(window, bubble, entry)
    entry.bind("<Control-Return>", lambda event: send(dialogue, on_send))
    window.bind("<Escape>", lambda event: hide_dialogue(dialogue))
    return dialogue


def is_open(dialogue):
    return dialogue.window.state() == "normal"


def show_dialogue(dialogue, x, y):
    dialogue.window.deiconify()
    place(dialogue.window, x, y)
    dialogue.window.lift()
    dialogue.entry.focus_force()


def hide_dialogue(dialogue):
    dialogue.window.withdraw()
