from config import DUCK_SIZE, TASKBAR_HEIGHT, TICK_MS
from motion import Duck, frame_index, step
from sprites import load_animations
from window import make_label, make_window, place, show, to_photos


def max_x(root):
    return root.winfo_screenwidth() - DUCK_SIZE


def ground_y(root):
    return root.winfo_screenheight() - DUCK_SIZE - TASKBAR_HEIGHT


def tick(root, label, photos, duck):
    step(duck, max_x(root))
    frames = photos[(duck.action, duck.direction)]
    show(label, frames[frame_index(duck, len(frames))])
    place(root, duck.x, ground_y(root))
    root.after(TICK_MS, tick, root, label, photos, duck)


def main():
    root = make_window()
    label = make_label(root)
    photos = to_photos(load_animations())
    duck = Duck(x=max_x(root) // 2)
    tick(root, label, photos, duck)
    root.mainloop()


if __name__ == "__main__":
    main()
