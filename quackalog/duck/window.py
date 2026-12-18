import ctypes
import ctypes.wintypes
import tkinter as tk

from PIL import ImageTk

from quackalog.duck.config import KEY_COLOUR

SPI_GETWORKAREA = 0x0030


def float_on_top(window):
    window.overrideredirect(True)
    window.attributes("-topmost", True)


# A frameless, always-on-top window whose KEY_COLOUR pixels are see-through.
# -transparentcolor works only on Windows, so run this with Windows Python.
def see_through(window):
    float_on_top(window)
    window.attributes("-transparentcolor", KEY_COLOUR)
    window.config(bg=KEY_COLOUR)


# Without this, Windows display scaling (e.g. 125%) stretches the window and blurs the text.
def make_crisp():
    ctypes.windll.shcore.SetProcessDpiAwareness(1)


def work_area_bottom():
    area = ctypes.wintypes.RECT()
    ctypes.windll.user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(area), 0)
    return area.bottom


def make_window():
    make_crisp()
    root = tk.Tk()
    see_through(root)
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
