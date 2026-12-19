import queue
import sys
from dataclasses import dataclass, field

from quackalog.brain.draft import draft_command
from quackalog.brain.respond import respond
from quackalog.core.background import in_thread
from quackalog.core.local_state import duck_name_or_default, saved_token
from quackalog.duck.card import close_card, is_open, layout_card, open_card
from quackalog.duck.config import ALERT_QUACK_TICKS, DUCK_SIZE, NAP_MS, TICK_MS
from quackalog.duck.dialogue import (make_dialogue, show_choices, show_listening, show_message, show_thinking,
                                     show_typing)
from quackalog.duck.mail import heading, mail_buttons, sentence
from quackalog.duck.mention import MentionList
from quackalog.duck.menu import bind_menu, make_menu
from quackalog.duck.motion import Duck, frame_index, hop_height, step
from quackalog.duck.pointer import bind_pointer
from quackalog.duck.sound import quack
from quackalog.duck.sprites import load_animations
from quackalog.duck.todo_panel import TodoPanel
from quackalog.duck.voice import start_listening, stop_listening
from quackalog.duck.welcome import welcome_back
from quackalog.duck.window import make_label, make_window, place, show, to_photos, work_area_bottom
from quackalog.git.git_info import require_repo
from quackalog.network.actions import chat
from quackalog.network.commands import NOT_CONNECTED, is_command, mention_names, run_command, teammates
from quackalog.network.mailbox import Mailbox
from quackalog.network.push_watch import watch_pushes
from quackalog.network.wire import NETWORK_ERRORS
from quackalog.team.todos import all_todos
from quackalog.team.whose import whose

GREETING = "Quack! I'm {duck}. Click me to talk, double-click to type, drag me anywhere, right-click for more."
NOT_HEARD = "Sorry, I didn't catch that. Click me and try again?"
NO_VOICE = "I can't hear right now. Check your mic, or double-click me to type instead."
NO_BRAIN = "Quack, my brain isn't answering right now. Try again in a moment?"
PROMPT = "What's on your mind? Start with @name or @team to message, or add task: @name task ..."
CONFIRM = "Shall I send this? Change anything you like first."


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
    drafts: queue.Queue = field(default_factory=queue.Queue)
    names: list = field(default_factory=list)
    todos: TodoPanel = None
    listening: object = None
    greeted: bool = False
    alert: dict = None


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


# Words meant for a teammate come back as a command to confirm; anything else is for the brain.
def reply_into(app, text):
    try:
        draft = draft_command(text, teammates(app.mailbox).values())
        if draft:
            app.drafts.put((CONFIRM, draft))
        else:
            app.replies.put(respond(app.mailbox.ask, text))
    except Exception as error:
        print(f"Reply failed: {error}", file=sys.stderr)
        app.replies.put(NO_BRAIN)


# The brain takes a few seconds, so it runs on its own thread and tick() picks up the answer.
def think(app, text):
    show_thinking(app.dialogue)
    present(app)
    in_thread(reply_into, app, text)


# A command that could not be sent comes back in the typing box, with the reason.
def send_command(app, text):
    problem = run_command(app.mailbox, text)
    if problem:
        app.drafts.put((problem, text))


def answer(app, text):
    if text and is_command(text):
        close_and(app, send_command, app, text)
    elif text:
        think(app, text)
    else:
        say(app, NOT_HEARD)


def start_listen(app):
    app.listening = start_listening(app.heard, app.replies.put)
    if app.listening:
        show_listening(app.dialogue, lambda: stop_listen(app))
        present(app)


def stop_listen(app):
    stop_listening(app.listening)
    app.listening = None
    show_thinking(app.dialogue)
    present(app)


def ask_for_text(app, prompt, on_send, text=""):
    show_typing(app.dialogue, prompt, on_send, lambda: close(app), text)
    present(app)


# Names for the @ list. Read ahead on a worker thread, so typing never waits for AWS.
def load_names(app):
    app.names = mention_names(app.mailbox)


def type_to_duck(app, prompt, text=""):
    in_thread(over_network, app, load_names, app)
    ask_for_text(app, prompt, lambda typed: answer(app, typed), text)


def start_typing(app):
    if not app.listening:
        type_to_duck(app, PROMPT)


# Network work leaves the UI thread; only a failure needs a bubble.
def over_network(app, work, *details):
    try:
        work(*details)
    except NETWORK_ERRORS as error:
        print(f"Network failed: {error!r}", file=sys.stderr)
        app.replies.put(NOT_CONNECTED)


def close_and(app, work, *details):
    close(app)
    in_thread(over_network, app, work, *details)


# Another message's bubble may be open when an alert comes in, so only its own buttons stop it.
def stop_alert(app, message):
    if app.alert is message:
        app.alert = None


def finish(app, message, work, *details):
    stop_alert(app, message)
    close_and(app, work, *details)


def reply_to(app, message):
    stop_alert(app, message)
    app.mailbox.dismiss(message)
    ask_for_text(app, f"Reply to {message['name']}",
                 lambda text: close_and(app, app.mailbox.send, chat(message["from"], text)))


def show_mail(app, message):
    quack()
    buttons = mail_buttons(message,
                           on_status=lambda status: finish(app, message, app.mailbox.answer_task, message, status),
                           on_reply=lambda: reply_to(app, message),
                           on_ok=lambda: finish(app, message, app.mailbox.dismiss, message),
                           on_add=lambda: finish(app, message, app.mailbox.take_back, message))
    show_choices(app.dialogue, sentence(message), buttons, heading(message))
    present(app)


def show_if_unanswered(app, message):
    if app.mailbox.is_unanswered(message):
        show_mail(app, message)


def start_alert(app, message):
    if app.mailbox.is_unanswered(message):
        app.alert = message


# An alert comes before other mail, and its bubble comes back until it is answered.
def show_next(app):
    if app.alert:
        show_mail(app, app.alert)
    else:
        take(app.mailbox.mail, lambda message: show_if_unanswered(app, message))


def is_quack_due(app):
    return app.duck.tick_count % ALERT_QUACK_TICKS == 0 and app.root.state() == "normal" and not app.listening


# The duck jumps and quacks until the alert is answered. Returns how high it is now.
def jump(app):
    if not app.alert:
        return 0
    if is_quack_due(app):
        quack()
    return hop_height(app.duck)


# Reads AWS, so it runs on its own thread. The duck still says hello if that fails.
def greet(app):
    try:
        text = welcome_back(app.mailbox)
    except Exception as error:
        print(f"Welcome back failed: {error!r}", file=sys.stderr)
        text = None
    app.greetings.put(text or GREETING.format(duck=duck_name_or_default()))


def change_todo(app, todo, status):
    in_thread(over_network, app, app.mailbox.change_todo, todo, status)


def show_todos(app):
    if app.todos and app.todos.is_open():
        app.todos.lift()
    else:
        app.todos = TodoPanel(app.root, lambda: all_todos(app.mailbox.code),
                              lambda todo, status: change_todo(app, todo, status))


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
    return [("Type to me", lambda: start_typing(app)),
            ("To-dos", lambda: show_todos(app)),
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
    take(app.drafts, lambda draft: type_to_duck(app, *draft))
    if is_free(app):
        take(app.greetings, lambda text: say_hello(app, text))
    if app.greeted and not app.alert:
        take(app.mailbox.alerts, lambda message: start_alert(app, message))
    if app.greeted and is_free(app):
        show_next(app)
    app.duck.paused = app.duck.sitting or is_open(card(app))
    step(app.duck, max_x(app.root))
    frames = app.photos[(app.duck.action, app.duck.direction)]
    show(app.label, frames[frame_index(app.duck, len(frames))])
    place(app.root, app.duck.x, app.duck.y - jump(app))
    app.root.after(TICK_MS, tick, app)


def make_app():
    root = make_window()
    app = App(root, make_label(root), to_photos(load_animations()),
              Duck(x=max_x(root) // 2, y=ground_y(root)), None, Mailbox(*whose(), saved_token()))
    app.dialogue = make_dialogue(root, lambda: on_escape(app))
    MentionList(app.dialogue.entry, lambda: app.names)
    return app


def bind_controls(app):
    bind_pointer(app.label, lambda: on_click(app), lambda: start_typing(app), lambda x, y: move_to(app, x, y))
    bind_menu(app.label, make_menu(app.root, menu_items(app)))


def main(on_ready):
    app = make_app()
    bind_controls(app)
    on_ready()
    app.mailbox.start()
    in_thread(watch_pushes, app.mailbox, require_repo())
    in_thread(greet, app)
    in_thread(over_network, app, load_names, app)
    tick(app)
    app.root.mainloop()
