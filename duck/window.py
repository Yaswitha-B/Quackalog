import tkinter as tk

from PIL import ImageTk

from config import KEY_COLOUR


# A frameless, always-on-top window whose KEY_COLOUR pixels are see-through.
# -transparentcolor works only on Windows, so run this with Windows Python.
def make_window():
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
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
