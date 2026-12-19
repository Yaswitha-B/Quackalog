import ctypes
import ctypes.wintypes
import tkinter as tk

from PIL import ImageTk

from quackalog.duck.config import DUCK_SIZE, KEY_COLOUR

NEAREST_MONITOR = 2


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


class MonitorInfo(ctypes.Structure):
    _fields_ = [("size", ctypes.wintypes.DWORD), ("whole", ctypes.wintypes.RECT), ("work", ctypes.wintypes.RECT),
                ("flags", ctypes.wintypes.DWORD)]


# The part of the monitor at this point that the taskbar leaves free: left, top, right, bottom.
def work_area(x, y):
    user32 = ctypes.windll.user32
    user32.MonitorFromPoint.restype = ctypes.wintypes.HMONITOR
    monitor = user32.MonitorFromPoint(ctypes.wintypes.POINT(x, y), NEAREST_MONITOR)
    info = MonitorInfo(size=ctypes.sizeof(MonitorInfo))
    user32.GetMonitorInfoW(ctypes.wintypes.HMONITOR(monitor), ctypes.byref(info))
    return info.work


# The monitor the duck is on, judged by its middle.
def duck_area(duck_x, duck_y):
    return work_area(duck_x + DUCK_SIZE // 2, duck_y + DUCK_SIZE // 2)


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
