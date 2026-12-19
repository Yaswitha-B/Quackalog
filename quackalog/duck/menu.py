import tkinter as tk

from quackalog.duck.config import ACCENT, ACCENT_INK, BORDER, SURFACE, TEXT, TEXT_FONT


def blank_menu(parent):
    return tk.Menu(parent, tearoff=False, bg=SURFACE, fg=TEXT, activebackground=ACCENT,
                   activeforeground=ACCENT_INK, font=TEXT_FONT, bd=1, relief="flat",
                   activeborderwidth=4, disabledforeground=BORDER)


# Each item is (label, command), and an empty label draws a line.
def make_menu(parent, items):
    menu = blank_menu(parent)
    for label, command in items:
        add_item(menu, label, command)
    return menu


def add_item(menu, label, command):
    if label:
        menu.add_command(label=label, command=command)
    else:
        menu.add_separator()


def bind_menu(widget, menu):
    widget.bind("<Button-3>", lambda event: menu.tk_popup(event.x_root, event.y_root))
