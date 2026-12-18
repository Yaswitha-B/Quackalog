import tkinter as tk

from PIL import ImageTk

from quackalog.duck.config import KEY_COLOUR


def float_on_top(window):
    window.overrideredirect(True)
    window.attributes("-topmost", True)


# A frameless, always-on-top window whose KEY_COLOUR pixels are see-through.
# -transparentcolor works only on Windows, so run this with Windows Python.
def make_window():
    root = tk.Tk()
    float_on_top(root)
    root.attributes("-transparentcolor", KEY_COLOUR)
    root.config(bg=KEY_COLOUR)
    root.bind("<Button-3>", lambda event: root.destroy())
    return root


def make_label(root):
    label = tk.Label(root, bg=KEY_COLOUR, bd=0)
    label.pack()
    return label


def to_photos(animations):
    return {key: [ImageTk.PhotoImage(frame) for frame in frames] for key, frames in animations.items()}


def show(label, photo):
    label.config(image=photo)


def place(root, x, y):
    root.geometry(f"+{x}+{y}")
