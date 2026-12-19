import sys
from functools import partial

from quackalog.brain.draft import draft_command
from quackalog.brain.respond import respond
from quackalog.core.background import in_thread
from quackalog.duck.app import ask_for_text, ask_if_online, close_and, over_network, present, say
from quackalog.duck.dialogue import show_listening, show_thinking
from quackalog.duck.voice import start_listening, stop_listening
from quackalog.network.commands import is_command, mention_names, run_command, teammates

NOT_HEARD = "Sorry, I didn't catch that. Click me and try again?"
NO_VOICE = "I can't hear right now. Check your mic, or double-click me to type instead."
NO_BRAIN = "Quack, my brain isn't answering right now. Try again in a moment?"
PROMPT = "What's on your mind? To reach a teammate, start with @name or @team. For a task: @name task ..."
CONFIRM = "Shall I send this? Change anything you like first."


# Words meant for a teammate come back as a command to confirm; anything else is for the brain.
def reply_into(app, text):
    try:
        draft = draft_command(text, app.teammates)
        if draft:
            app.drafts.put((CONFIRM, draft))
        else:
            app.replies.put(respond(partial(ask_if_online, app), text))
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


def on_heard(app, text):
    if text is None:
        say(app, NO_VOICE)
    else:
        answer(app, text)


# Names for the @ list and for drafts. Read ahead on a worker thread, so typing never waits for the network.
def load_names(app):
    app.names = mention_names(app.mailbox)
    app.teammates = list(teammates(app.mailbox).values())


def type_to_duck(app, prompt, text=""):
    in_thread(over_network, app, load_names, app)
    ask_for_text(app, prompt, lambda typed: answer(app, typed), text)


def start_typing(app):
    if not app.listening:
        type_to_duck(app, PROMPT)
