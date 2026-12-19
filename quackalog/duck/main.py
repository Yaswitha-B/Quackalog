import queue
import sys
from dataclasses import dataclass, field

from quackalog.core.background import in_thread
from quackalog.duck.card import close_card, is_open, layout_card, open_card
from quackalog.duck.config import DUCK_NAME, DUCK_SIZE, NAP_MS, TICK_MS
from quackalog.duck.dialogue import (make_dialogue, show_choices, show_listening, show_message, show_thinking,
                                     show_typing)
from quackalog.duck.mail import mail_buttons, sentence
from quackalog.duck.menu import bind_menu, make_menu
from quackalog.duck.motion import Duck, frame_index, step
from quackalog.duck.pointer import bind_pointer
from quackalog.duck.reply import reply
from quackalog.duck.sound import quack
from quackalog.duck.sprites import load_animations
from quackalog.duck.voice import start_listening, stop_listening
from quackalog.duck.welcome import welcome_back
from quackalog.duck.window import make_label, make_window, place, show, to_photos, work_area_bottom
from quackalog.git.git_info import require_repo
from quackalog.network.actions import chat
from quackalog.network.commands import NOT_CONNECTED, SEND_ERRORS
from quackalog.network.mailbox import Mailbox
from quackalog.network.push_watch import watch_pushes
from quackalog.team.whose import whose

GREETING = f"Quack! I'm {DUCK_NAME}. Click me to talk, double-click to type, drag me anywhere, right-click for more."
NOT_HEARD = "Sorry, I didn't catch that. Click me and try again?"
NO_VOICE = "I can't hear right now. Check your mic, or double-click me to type instead."
NO_BRAIN = "Quack, my brain isn't answering right now. Try again in a moment?"
PROMPT = "What's on your mind? Start with @name or @team to message, or task @name to give a task."
NO_TASKS = "You have no open tasks. Quack!"


@dataclass
class App:
    root: object
    label: object
    photos: dict
    duck: Duck
    dialogue: object
    mailbox: Mailbox
    heard: queue.Queue = field(default_factory=queue.Queue)
    replies: queue.Queue = field(default_factory=queue.Queue)
    greetings: queue.Queue = field(default_factory=queue.Queue)
    listening: object = None
    greeted: bool = False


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


def reply_into(app, text):
    try:
        app.replies.put(reply(text, app.mailbox))
    except Exception as error:
        print(f"Reply failed: {error}", file=sys.stderr)
        app.replies.put(NO_BRAIN)


# The brain takes a few seconds, so it runs on its own thread and tick() picks up the answer.
def think(app, text):
    show_thinking(app.dialogue)
    present(app)
    in_thread(reply_into, app, text)


def answer(app, text):
    if text:
        think(app, text)
    else:
        say(app, NOT_HEARD)


def start_listen(app):
    app.listening = start_listening(app.heard)
    show_listening(app.dialogue, lambda: stop_listen(app))
    present(app)


def stop_listen(app):
    stop_listening(app.listening)
    app.listening = None
    show_thinking(app.dialogue)
    present(app)


def ask_for_text(app, prompt, on_send):
    show_typing(app.dialogue, prompt, on_send, lambda: close(app))
    present(app)


def start_typing(app):
    if not app.listening:
        ask_for_text(app, PROMPT, lambda text: answer(app, text))


# Network work leaves the UI thread; only a failure needs a bubble.
def over_network(app, work, *details):
    try:
        work(*details)
    except SEND_ERRORS as error:
        print(f"Network failed: {error!r}", file=sys.stderr)
        app.replies.put(NOT_CONNECTED)


def close_and(app, work, *details):
    close(app)
    in_thread(over_network, app, work, *details)


def reply_to(app, message):
    app.mailbox.dismiss(message)
    ask_for_text(app, f"Reply to {message['name']}",
                 lambda text: close_and(app, app.mailbox.send, chat(message["from"], text)))


def show_mail(app, message):
    quack()
    buttons = mail_buttons(message,
                           on_status=lambda status: close_and(app, app.mailbox.answer_task, message, status),
                           on_reply=lambda: reply_to(app, message),
                           on_ok=lambda: close_and(app, app.mailbox.dismiss, message))
    show_choices(app.dialogue, sentence(message), buttons)
    present(app)


# Reads AWS, so it runs on its own thread. The duck still says hello if that fails.
def greet(app, repo_root):
    try:
        text = welcome_back(app.mailbox, repo_root)
    except Exception as error:
        print(f"Welcome back failed: {error!r}", file=sys.stderr)
        text = None
    app.greetings.put(text or GREETING)


def list_tasks(app):
    if app.mailbox.load_tasks() == 0:
        app.replies.put(NO_TASKS)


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
    return [("My tasks", lambda: close_and(app, list_tasks, app)),
            ("", None),
            ("Sit here", lambda: sit_here(app)),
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


# Worker threads never touch Tk; they drop results in a queue that the UI thread empties here.
def take(inbox, handle):
    if not inbox.empty():
        handle(inbox.get())


def say_hello(app, text):
    app.greeted = True
    say(app, text)


# The greeting and mail wait while a bubble is open or the duck naps.
def is_free(app):
    return not is_open(card(app)) and app.root.state() == "normal"


def tick(app):
    take(app.heard, lambda text: on_heard(app, text))
    take(app.replies, lambda text: say(app, text))
    if is_free(app):
        take(app.greetings, lambda text: say_hello(app, text))
    if is_free(app) and app.greeted:
        take(app.mailbox.mail, lambda message: show_mail(app, message))
    app.duck.paused = app.duck.sitting or is_open(card(app))
    step(app.duck, max_x(app.root))
    frames = app.photos[(app.duck.action, app.duck.direction)]
    show(app.label, frames[frame_index(app.duck, len(frames))])
    place(app.root, app.duck.x, app.duck.y)
    app.root.after(TICK_MS, tick, app)


def make_app():
    root = make_window()
    app = App(root, make_label(root), to_photos(load_animations()),
              Duck(x=max_x(root) // 2, y=ground_y(root)), None, Mailbox(*whose()))
    app.dialogue = make_dialogue(root, lambda: on_escape(app))
    return app


def bind_controls(app):
    bind_pointer(app.label, lambda: on_click(app), lambda: start_typing(app), lambda x, y: move_to(app, x, y))
    bind_menu(app.label, make_menu(app.root, menu_items(app)))


def main():
    app = make_app()
    bind_controls(app)
    app.mailbox.start()
    repo_root = require_repo()
    in_thread(watch_pushes, app.mailbox, repo_root)
    in_thread(greet, app, repo_root)
    tick(app)
    app.root.mainloop()
