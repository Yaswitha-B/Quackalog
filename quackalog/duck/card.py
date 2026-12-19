import tkinter as tk
from dataclasses import dataclass

from quackalog.duck.config import (BORDER, CARD_GAP, CARD_PAD, CARD_RADIUS, CARD_WIDTH, DUCK_SIZE, KEY_COLOUR,
                                   SURFACE, TAIL_SIZE)
from quackalog.duck.motion import clamp
from quackalog.duck.window import duck_area, see_through


# The card is a see-through window with a rounded speech-bubble shape drawn on a canvas.
# Its content goes in `body`; layout_card sizes the bubble to the content and points
# the tail at the duck, above it when there's room and below it near the top of the screen.
@dataclass
class Card:
    window: tk.Toplevel
    canvas: tk.Canvas
    body: tk.Frame
    body_item: int


def make_card(root):
    window = tk.Toplevel(root)
    see_through(window)
    canvas = tk.Canvas(window, bg=KEY_COLOUR, highlightthickness=0, bd=0)
    canvas.pack()
    body = tk.Frame(canvas, bg=SURFACE)
    body_item = canvas.create_window(0, 0, window=body, anchor="nw", width=CARD_WIDTH - 2 * CARD_PAD)
    window.withdraw()
    return Card(window, canvas, body, body_item)


def rounded_points(left, top, right, bottom, radius):
    return [left + radius, top, right - radius, top, right, top, right, top + radius,
            right, bottom - radius, right, bottom, right - radius, bottom, left + radius, bottom,
            left, bottom, left, bottom - radius, left, top + radius, left, top]


def draw_bubble(canvas, top, bottom):
    canvas.create_polygon(rounded_points(1, top, CARD_WIDTH - 2, bottom, CARD_RADIUS),
                          smooth=True, fill=SURFACE, outline=BORDER, tags="shape")


def draw_tail(canvas, x, edge_y, way):
    base_y = edge_y - way
    tip_y = edge_y + way * TAIL_SIZE
    canvas.create_polygon(x, base_y, x + TAIL_SIZE * 1.5, base_y, x + 3, tip_y,
                          fill=SURFACE, outline=BORDER, tags="shape")
    canvas.create_line(x + 1, base_y, x + TAIL_SIZE * 1.5 - 1, base_y, fill=SURFACE, width=3, tags="shape")


def draw_shape(canvas, height, tail_x, below):
    top = TAIL_SIZE if below else 1
    canvas.delete("shape")
    draw_bubble(canvas, top, top + height)
    draw_tail(canvas, tail_x, top if below else top + height, -1 if below else 1)


def content_height(card):
    card.body.update_idletasks()
    return card.body.winfo_reqheight() + 2 * CARD_PAD


def duck_centre(duck_x):
    return duck_x + DUCK_SIZE // 2


def card_left(area, duck_x):
    return clamp(duck_centre(duck_x) - CARD_WIDTH // 2, area.left, area.right - CARD_WIDTH)


def tail_x(left, duck_x):
    return clamp(duck_centre(duck_x) - left - TAIL_SIZE, CARD_RADIUS, CARD_WIDTH - CARD_RADIUS - 2 * TAIL_SIZE)


# Never past the edge of the screen, so its buttons can always be reached.
def card_top(area, duck_y, total, below):
    top = duck_y + DUCK_SIZE + CARD_GAP if below else duck_y - total - CARD_GAP
    return clamp(top, area.top, area.bottom - total)


def layout_card(card, duck_x, duck_y):
    height = content_height(card)
    total = height + TAIL_SIZE + 1
    area = duck_area(duck_x, duck_y)
    below = duck_y - total - CARD_GAP < area.top
    left = card_left(area, duck_x)
    card.canvas.config(width=CARD_WIDTH, height=total)
    card.canvas.coords(card.body_item, CARD_PAD, CARD_PAD + (TAIL_SIZE if below else 1))
    draw_shape(card.canvas, height, tail_x(left, duck_x), below)
    card.window.geometry(f"{CARD_WIDTH}x{total}+{left}+{card_top(area, duck_y, total, below)}")


def is_open(card):
    return card.window.state() == "normal"


def open_card(card, duck_x, duck_y):
    card.window.deiconify()
    layout_card(card, duck_x, duck_y)
    card.window.lift()


def close_card(card):
    card.window.withdraw()
