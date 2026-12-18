from dataclasses import dataclass

from quackalog.duck.config import DOUBLE_CLICK_MS, DRAG_THRESHOLD


# Tells a click, a double click and a drag apart on one widget.
# A click waits DOUBLE_CLICK_MS so a second click can turn it into a double click;
# a press that moves more than DRAG_THRESHOLD pixels is a drag and never a click.
@dataclass
class Pointer:
    grab_x: int = 0
    grab_y: int = 0
    start_x: int = 0
    start_y: int = 0
    dragging: bool = False
    pending: str = ""


def press(pointer, event):
    pointer.grab_x, pointer.grab_y = event.x, event.y
    pointer.start_x, pointer.start_y = event.x_root, event.y_root
    pointer.dragging = False


def moved_far(pointer, event):
    return abs(event.x_root - pointer.start_x) + abs(event.y_root - pointer.start_y) > DRAG_THRESHOLD


def drag(pointer, event, on_move):
    pointer.dragging = pointer.dragging or moved_far(pointer, event)
    if pointer.dragging:
        on_move(event.x_root - pointer.grab_x, event.y_root - pointer.grab_y)


def fire_click(pointer, on_click):
    pointer.pending = ""
    on_click()


def release(widget, pointer, on_click, on_double):
    if pointer.dragging:
        return
    if pointer.pending:
        widget.after_cancel(pointer.pending)
        pointer.pending = ""
        on_double()
    else:
        pointer.pending = widget.after(DOUBLE_CLICK_MS, fire_click, pointer, on_click)


def bind_pointer(widget, on_click, on_double, on_move):
    pointer = Pointer()
    widget.bind("<ButtonPress-1>", lambda event: press(pointer, event))
    widget.bind("<B1-Motion>", lambda event: drag(pointer, event, on_move))
    widget.bind("<ButtonRelease-1>", lambda event: release(widget, pointer, on_click, on_double))
