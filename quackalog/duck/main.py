from quackalog.duck.config import DIALOGUE_HEIGHT, DIALOGUE_WIDTH, DUCK_SIZE, TASKBAR_HEIGHT, TICK_MS
from quackalog.duck.dialogue import hide_dialogue, is_open, make_dialogue, show_dialogue
from quackalog.duck.motion import Duck, clamp, frame_index, step
from quackalog.duck.reply import reply
from quackalog.duck.sprites import load_animations
from quackalog.duck.window import make_label, make_window, place, show, to_photos


def max_x(root):
    return root.winfo_screenwidth() - DUCK_SIZE


def ground_y(root):
    return root.winfo_screenheight() - DUCK_SIZE - TASKBAR_HEIGHT


def dialogue_x(root, duck):
    return clamp(duck.x, 0, root.winfo_screenwidth() - DIALOGUE_WIDTH)


def dialogue_y(root):
    return ground_y(root) - DIALOGUE_HEIGHT


def toggle_dialogue(root, dialogue, duck):
    if is_open(dialogue):
        hide_dialogue(dialogue)
    else:
        show_dialogue(dialogue, dialogue_x(root, duck), dialogue_y(root))


def tick(root, label, photos, duck, dialogue):
    duck.paused = is_open(dialogue)
    step(duck, max_x(root))
    frames = photos[(duck.action, duck.direction)]
    show(label, frames[frame_index(duck, len(frames))])
    place(root, duck.x, ground_y(root))
    root.after(TICK_MS, tick, root, label, photos, duck, dialogue)


def main():
    root = make_window()
    label = make_label(root)
    photos = to_photos(load_animations())
    duck = Duck(x=max_x(root) // 2)
    dialogue = make_dialogue(root, reply)
    root.bind("<Button-1>", lambda event: toggle_dialogue(root, dialogue, duck))
    tick(root, label, photos, duck, dialogue)
    root.mainloop()
