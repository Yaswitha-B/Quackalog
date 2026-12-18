import queue
from dataclasses import dataclass

from quackalog.duck.card import close_card, is_open, layout_card, open_card
from quackalog.duck.config import DUCK_NAME, DUCK_SIZE, NAP_MS, TICK_MS
from quackalog.duck.dialogue import make_dialogue, show_listening, show_message, show_thinking, show_typing
from quackalog.duck.menu import bind_menu, make_menu
from quackalog.duck.motion import Duck, frame_index, step
from quackalog.duck.pointer import bind_pointer
from quackalog.duck.reply import reply
from quackalog.duck.sound import quack
from quackalog.duck.sprites import load_animations
from quackalog.duck.voice import start_listening, stop_listening
from quackalog.duck.window import make_label, make_window, place, show, to_photos, work_area_bottom

GREETING = f"Quack! I'm {DUCK_NAME}. Click me to talk, double-click to type, drag me anywhere, right-click for more."
NOT_HEARD = "Sorry, I didn't catch that. Click me and try again?"
NO_VOICE = "I can't hear right now: voice needs Amazon Transcribe. Double-click me to type instead."


@dataclass
class App:
    root: object
    label: object
    photos: dict
    duck: Duck
    dialogue: object
    heard: queue.Queue
    listening: object = None


def max_x(root):
    return root.winfo_screenwidth() - DUCK_SIZE


def ground_y(root):
    return work_area_bottom() - DUCK_SIZE


def card(app):
    return app.dialogue.card


def present(app):
    open_card(card(app), app.duck.x, app.duck.y)


def close(app):
    close_card(card(app))


def say(app, text):
    quack()
    show_message(app.dialogue, text, lambda: close(app))
    present(app)


def answer(app, text):
    say(app, reply(text) if text else NOT_HEARD)


def start_listen(app):
    app.listening = start_listening(app.heard)
    show_listening(app.dialogue, lambda: stop_listen(app))
    present(app)


def stop_listen(app):
    stop_listening(app.listening)
    app.listening = None
    show_thinking(app.dialogue)
    present(app)


def start_typing(app):
    if not app.listening:
        show_typing(app.dialogue, lambda text: answer(app, text), lambda: close(app))
        present(app)


def on_click(app):
    if app.listening:
        stop_listen(app)
    elif is_open(card(app)):
        close(app)
    else:
        start_listen(app)


def on_escape(app):
    if app.listening:
        stop_listen(app)
    else:
        close(app)


def move_to(app, x, y):
    app.duck.x, app.duck.y = x, y
    app.duck.sitting = True
    place(app.root, x, y)
    if is_open(card(app)):
        layout_card(card(app), x, y)


def sit_here(app):
    app.duck.sitting = True


def roam(app):
    app.duck.sitting = False
    app.duck.y = ground_y(app.root)


def wake(app):
    app.root.deiconify()
    roam(app)


def nap(app):
    close(app)
    app.root.withdraw()
    app.root.after(NAP_MS, wake, app)


def menu_items(app):
    return [("Sit here", lambda: sit_here(app)),
            ("Go to top", lambda: move_to(app, app.duck.x, 0)),
            ("Nap 30 min", lambda: nap(app)),
            ("Roam", lambda: roam(app)),
            ("", None),
            ("Quit", app.root.destroy)]


def on_heard(app, text):
    if text is None:
        say(app, NO_VOICE)
    else:
        answer(app, text)


def check_heard(app):
    if not app.heard.empty():
        on_heard(app, app.heard.get())


def tick(app):
    check_heard(app)
    app.duck.paused = app.duck.sitting or is_open(card(app))
    step(app.duck, max_x(app.root))
    frames = app.photos[(app.duck.action, app.duck.direction)]
    show(app.label, frames[frame_index(app.duck, len(frames))])
    place(app.root, app.duck.x, app.duck.y)
    app.root.after(TICK_MS, tick, app)


def make_app():
    root = make_window()
    app = App(root, make_label(root), to_photos(load_animations()),
              Duck(x=max_x(root) // 2, y=ground_y(root)), None, queue.Queue())
    app.dialogue = make_dialogue(root, lambda: on_escape(app))
    return app


def bind_controls(app):
    bind_pointer(app.label, lambda: on_click(app), lambda: start_typing(app), lambda x, y: move_to(app, x, y))
    bind_menu(app.label, make_menu(app.root, menu_items(app)))


def main():
    app = make_app()
    bind_controls(app)
    tick(app)
    app.root.after(600, say, app, GREETING)
    app.root.mainloop()
