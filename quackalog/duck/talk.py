import queue
import sys
from functools import partial

from quackalog.brain.draft import draft_command
from quackalog.brain.respond import respond
from quackalog.core.background import in_thread
from quackalog.core.text import clip
from quackalog.duck.app import ask_for_text, ask_if_online, close, close_and, present, problem_with, say
from quackalog.duck.dialogue import fill_entry, show_listening, show_thinking
from quackalog.duck.voice import start_listening, stop_listening
from quackalog.network.actions import TEAM
from quackalog.network.commands import is_command, mention_names, run_command, teammates

LISTENING = "I'm listening. Click me or Done when you've finished."
NOT_HEARD = "Sorry, I didn't catch that. Click me and try again?"
NO_VOICE = "I can't hear right now. Check your mic, or double-click me to type instead."
NO_BRAIN = "Quack, my brain isn't answering right now. Try again in a moment?"
PROMPT = "What's on your mind? To reach a teammate, start with @name or @team. For a task: @name task ..."
NO_TEAMMATES = "Nobody else is on your team here yet, so there's nobody to send this to."
CONFIRM = "Shall I send this? Change anything you like first, or press Cancel to keep it as a note."


def answer_note(app, text):
    app.replies.put(respond(partial(ask_if_online, app), text))


# Words meant for a teammate come back as a command to confirm; anything else is for the brain.
def draft_or_answer(app, text):
    draft = draft_command(text, app.teammates)
    if draft:
        app.drafts.put((CONFIRM, partial(answer, app), draft, partial(keep_as_note, app, text)))
    else:
        answer_note(app, text)


def reply_into(app, work, text):
    try:
        work(app, text)
    except Exception as error:
        print(f"Reply failed: {error}", file=sys.stderr)
        app.replies.put(NO_BRAIN)


# The brain takes a few seconds, so it runs on its own thread and tick() picks up the answer.
def think(app, work, text):
    show_thinking(app.dialogue)
    present(app)
    in_thread(reply_into, app, work, text)


# The AI took a note for a message, so what was said is answered and saved after all.
def keep_as_note(app, text):
    fill_entry(app.dialogue.entry, "")
    think(app, answer_note, text)


def is_for_empty_team(app, text):
    return bool(app.names) and not app.teammates and text.lower().startswith(f"@{TEAM}")


# A command that could not be sent comes back in the typing box, with the reason.
def send_command(app, text):
    problem = NO_TEAMMATES if is_for_empty_team(app, text) else run_command(app.mailbox, text)
    if problem:
        app.drafts.put((problem, partial(answer, app), text))
    else:
        app.notices.put(clip(f"Sent: {text}"))


def answer(app, text):
    if text and is_command(text):
        close_and(app, send_command, app, text)
    elif text:
        think(app, draft_or_answer, text)
    else:
        say(app, NOT_HEARD)


def listen_bubble(app, text):
    show_listening(app.dialogue, text, lambda: stop_listen(app), lambda: cancel_listen(app))
    present(app)


def start_listen(app):
    app.listening = start_listening(app.heard, app.hints.put)
    if app.listening:
        listen_bubble(app, LISTENING)


def close_mic(app):
    stop_listening(app.listening)
    app.listening = None


def stop_listen(app):
    close_mic(app)
    show_thinking(app.dialogue)
    present(app)


# The words still arrive, but in the old queue, where nobody looks.
def cancel_listen(app):
    close_mic(app)
    app.heard = queue.Queue()
    close(app)


def on_heard(app, text):
    if text is None:
        say(app, NO_VOICE)
    else:
        answer(app, text)


# Names for the @ list and for drafts. Read ahead on a worker thread, so typing never waits for the network.
def read_names(app):
    app.names = mention_names(app.mailbox)
    app.teammates = list(teammates(app.mailbox).values())


# Being offline needs no bubble here: the list is just not up to date.
def load_names(app):
    in_thread(problem_with, read_names, app)


def start_typing(app):
    if not app.listening:
        load_names(app)
        ask_for_text(app, PROMPT, partial(answer, app))
