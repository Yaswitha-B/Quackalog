import queue
import sys
from dataclasses import dataclass, field

from quackalog.core.background import in_thread
from quackalog.core.text import section
from quackalog.duck.card import close_card, is_open, open_card
from quackalog.duck.config import NOTICE_MS
from quackalog.duck.dialogue import is_typing, show_choices, show_message, show_typing, shown_text
from quackalog.duck.motion import Duck
from quackalog.duck.sound import quack
from quackalog.duck.todo_panel import TodoPanel
from quackalog.network.commands import NOT_CONNECTED
from quackalog.network.mailbox import Mailbox
from quackalog.network.wire import NETWORK_ERRORS, Refused


# What every part of the duck shares. Worker threads never touch Tk: they drop
# results in these queues, and tick() in main.py picks them up.
@dataclass
class App:
    root: object
    label: object
    photos: dict
    duck: Duck
    dialogue: object
    mailbox: Mailbox
    repo: object
    heard: queue.Queue = field(default_factory=queue.Queue)
    hints: queue.Queue = field(default_factory=queue.Queue)
    replies: queue.Queue = field(default_factory=queue.Queue)
    greetings: queue.Queue = field(default_factory=queue.Queue)
    drafts: queue.Queue = field(default_factory=queue.Queue)
    notices: queue.Queue = field(default_factory=queue.Queue)
    problems: queue.Queue = field(default_factory=queue.Queue)
    names: list = field(default_factory=list)
    teammates: list = field(default_factory=list)
    todos: TodoPanel = None
    listening: object = None
    greeted: bool = False
    alert: dict = None
    nap_timer: str = ""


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


def show_list(app, title, lines):
    show_message(app.dialogue, section(title, lines), lambda: close(app))
    present(app)


def close_notice(app, text):
    if shown_text(app.dialogue) == text and not is_busy(app):
        close(app)


# A quiet bubble that goes away by itself, for good news that needs no answer.
def notice(app, text):
    show_choices(app.dialogue, text, [])
    present(app)
    app.root.after(NOTICE_MS, close_notice, app, text)


def ask_for_text(app, prompt, on_send, text=""):
    show_typing(app.dialogue, prompt, on_send, lambda: close(app), text)
    present(app)


# For the brain, which can answer without the team: it says no at once when offline, instead of waiting.
def ask_if_online(app, do, **details):
    if not app.mailbox.link.connected.is_set():
        raise ConnectionError("The duck is offline.")
    return app.mailbox.ask(do, **details)


# Does the work and returns what went wrong, in words for the person, or None.
def problem_with(work, *details):
    try:
        work(*details)
    except Refused as error:
        return str(error)
    except NETWORK_ERRORS as error:
        print(f"Network failed: {error!r}", file=sys.stderr)
        return NOT_CONNECTED


# Network work leaves the UI thread; only a failure needs a bubble.
def over_network(app, work, *details):
    problem = problem_with(work, *details)
    if problem:
        app.replies.put(problem)


def close_and(app, work, *details):
    close(app)
    in_thread(over_network, app, work, *details)


# The greeting and mail wait while a bubble is open or the duck naps.
def is_free(app):
    return not is_open(card(app)) and is_awake(app)


def is_awake(app):
    return app.root.state() == "normal"


# Nothing may replace the bubble while the person is talking or typing in it.
def is_busy(app):
    return bool(app.listening) or is_typing(app.dialogue)


def take(inbox, handle):
    if not inbox.empty():
        handle(inbox.get())
