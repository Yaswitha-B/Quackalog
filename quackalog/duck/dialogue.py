import tkinter as tk
from dataclasses import dataclass

from quackalog.core.local_state import duck_name_or_default
from quackalog.duck.card import Card, make_card
from quackalog.duck.config import (ACCENT, ACCENT_INK, BORDER, CODE_FONT, HINT_FONT, INPUT_BG, MESSAGE_ROWS, MUTED,
                                   NAME_FONT, SURFACE, SURFACE_RAISED, TEXT, TEXT_FONT)

SCROLL_HINT = "scroll for more"


# One card, four looks: a message, listening, thinking and typing.
# Each show_* sets the status, the text, whether the input shows and which buttons sit at the bottom.
@dataclass
class Dialogue:
    card: Card
    status: tk.Label
    message: tk.Text
    entry: tk.Text
    actions: tk.Frame


def make_label(parent, font, colour, **options):
    return tk.Label(parent, bg=SURFACE, fg=colour, font=font, bd=0, **options)


def make_header(body):
    header = tk.Frame(body, bg=SURFACE)
    header.pack(fill="x")
    make_label(header, NAME_FONT, ACCENT, text=duck_name_or_default()).pack(side="left")
    status = make_label(header, HINT_FONT, MUTED)
    status.pack(side="right")
    return status


def make_message(body):
    message = tk.Text(body, height=1, font=TEXT_FONT, wrap="word", bg=SURFACE, fg=TEXT, relief="flat", bd=0,
                      highlightthickness=0, state="disabled", cursor="arrow")
    message.pack(fill="x", pady=(6, 0))
    return message


# Lines as they are wrapped on screen, once the bubble has its width. Tk has this count, but tkinter's own version differs between Pythons.
def count_rows(message):
    message.update_idletasks()
    return message.tk.call(message, "count", "-update", "-displaylines", "1.0", "end")


# Grows with the text up to MESSAGE_ROWS, then scrolls.
def fill_message(message, text):
    message.config(state="normal")
    fill_entry(message, text)
    message.config(state="disabled", height=min(count_rows(message), MESSAGE_ROWS))


def make_entry(body):
    return tk.Text(body, height=4, font=CODE_FONT, wrap="word", undo=True, bg=INPUT_BG, fg=TEXT,
                   insertbackground=TEXT, relief="flat", padx=8, pady=6, highlightthickness=1,
                   highlightbackground=BORDER, highlightcolor=MUTED)


def make_actions(body):
    return tk.Frame(body, bg=SURFACE)


# Tk keeps an emptied frame's old height, so the button row is unpacked when it has no buttons.
def show_actions(actions, visible):
    if visible:
        actions.pack(fill="x", side="bottom", pady=(12, 0))
    else:
        actions.pack_forget()


def make_dialogue(root, on_escape):
    card = make_card(root)
    status = make_header(card.body)
    message = make_message(card.body)
    actions = make_actions(card.body)
    entry = make_entry(card.body)
    card.window.bind("<Escape>", lambda event: on_escape())
    return Dialogue(card, status, message, entry, actions)


def make_button(parent, text, command, primary):
    colours = (ACCENT, ACCENT_INK) if primary else (SURFACE_RAISED, TEXT)
    button = tk.Label(parent, text=text, bg=colours[0], fg=colours[1], font=TEXT_FONT, padx=14, pady=4,
                      cursor="hand2")
    button.bind("<Button-1>", lambda event: command())
    button.pack(side="right", padx=(8, 0))


def set_buttons(dialogue, buttons):
    for child in dialogue.actions.winfo_children():
        child.destroy()
    for text, command, primary in reversed(buttons):
        make_button(dialogue.actions, text, command, primary)
    show_actions(dialogue.actions, bool(buttons))


def shown_text(dialogue):
    return dialogue.message.get("1.0", "end-1c")


def set_text(dialogue, status, message):
    fill_message(dialogue.message, message)
    is_long = count_rows(dialogue.message) > MESSAGE_ROWS
    dialogue.status.config(text=status or (SCROLL_HINT if is_long else ""))


def show_entry(dialogue, visible):
    if visible:
        dialogue.entry.pack(fill="x", pady=(10, 0))
        dialogue.entry.focus_force()
    else:
        dialogue.entry.pack_forget()


def is_typing(dialogue):
    return bool(dialogue.entry.winfo_viewable())


def show_choices(dialogue, text, buttons, status=""):
    set_text(dialogue, status, text)
    show_entry(dialogue, False)
    set_buttons(dialogue, buttons)


def show_message(dialogue, text, on_ok):
    show_choices(dialogue, text, [("Copy", lambda: copy_text(dialogue.message, text), False), ("OK", on_ok, True)])


def show_listening(dialogue, text, on_done, on_cancel):
    show_choices(dialogue, text, [("Cancel", on_cancel, False), ("Done", on_done, True)], "listening")


def show_thinking(dialogue):
    show_choices(dialogue, "Hmm, let me think...", [], "thinking")


def fill_entry(entry, text):
    entry.delete("1.0", "end")
    entry.insert("1.0", text)


# Without `text`, the box keeps what was typed before it was cancelled.
def show_typing(dialogue, prompt, on_send, on_cancel, text=""):
    set_text(dialogue, "Ctrl+Enter to send", prompt)
    if text:
        fill_entry(dialogue.entry, text)
    show_entry(dialogue, True)
    dialogue.entry.bind("<Control-Return>", lambda event: send_typed(dialogue, on_send))
    set_buttons(dialogue, [("Cancel", on_cancel, False), ("Send", lambda: send_typed(dialogue, on_send), True)])


def copy_text(widget, text):
    widget.clipboard_clear()
    widget.clipboard_append(text)


def read_entry(entry):
    return entry.get("1.0", "end-1c").strip()


def send_typed(dialogue, on_send):
    text = read_entry(dialogue.entry)
    dialogue.entry.delete("1.0", "end")
    if text:
        on_send(text)
    return "break"
