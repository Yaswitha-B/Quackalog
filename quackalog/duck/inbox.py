from functools import partial

from quackalog.duck.app import ask_for_text, close_and, is_awake, present, problem_with, take
from quackalog.duck.config import ALERT_QUACK_TICKS
from quackalog.duck.dialogue import show_choices
from quackalog.duck.mail import heading, mail_buttons
from quackalog.duck.motion import hop_height
from quackalog.duck.sound import quack
from quackalog.network.actions import chat
from quackalog.team.sentences import sentence


# Another message's bubble may be open when an alert comes in, so only its own buttons stop it.
def stop_alert(app, message):
    if app.alert is message:
        app.alert = None


def finish(app, message, work, *details):
    stop_alert(app, message)
    close_and(app, work, *details)


# A reply that could not be sent comes back in the typing box, with the reason.
def send_reply(app, message, text):
    problem = problem_with(app.mailbox.send, chat(message["from"], text))
    if problem:
        app.drafts.put((problem, partial(close_and, app, send_reply, app, message), text))
    else:
        app.notices.put(f"Sent to {message['name']}.")


def reply_to(app, message):
    stop_alert(app, message)
    app.mailbox.dismiss(message)
    ask_for_text(app, f"Reply to {message['name']}", partial(close_and, app, send_reply, app, message))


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
    return app.duck.tick_count % ALERT_QUACK_TICKS == 0 and is_awake(app) and not app.listening


# The duck jumps and quacks until the alert is answered. Returns how high it is now.
def jump(app):
    if not app.alert:
        return 0
    if is_quack_due(app):
        quack()
    return hop_height(app.duck)
