import sys

from quackalog.core.background import in_thread
from quackalog.core.local_state import duck_name_or_default, saved_token
from quackalog.core.lock import was_called
from quackalog.duck.app import App, ask_for_text, card, is_awake, is_busy, is_free, notice, say, take
from quackalog.duck.card import is_open
from quackalog.duck.config import DUCK_SIZE, TICK_MS
from quackalog.duck.controls import bind_controls, on_escape, wake
from quackalog.duck.dialogue import make_dialogue
from quackalog.duck.inbox import jump, show_next, start_alert
from quackalog.duck.mention import MentionList
from quackalog.duck.motion import Duck, frame_index, step
from quackalog.duck.solo_mailbox import SoloMailbox
from quackalog.duck.sprites import load_animations
from quackalog.duck.talk import listen_bubble, load_names, on_heard
from quackalog.duck.welcome import welcome_back
from quackalog.duck.window import duck_area, make_label, make_window, place, show, to_photos, work_area
from quackalog.git.git_info import require_repo
from quackalog.journal.decisions import share_decisions
from quackalog.network.logs import TEAM_UPDATES, mark_log_seen
from quackalog.network.mailbox import Mailbox
from quackalog.network.push_watch import watch_pushes
from quackalog.team.solo import is_solo
from quackalog.team.whose import whose

GREETING = "Quack! I'm {duck}. Click me to talk, double-click to type, drag me anywhere, right-click for more."



# Waits for the mailbox, so it runs on its own thread. The duck still says hello if that fails.
def greet(app):
    try:
        text, updates = welcome_back(app.mailbox)
    except Exception as error:
        print(f"Welcome back failed: {error!r}", file=sys.stderr)
        text, updates = None, []
    app.greetings.put((text or GREETING.format(duck=duck_name_or_default()), updates))


def say_hello(app, text, updates):
    app.greeted = True
    say(app, text)
    mark_log_seen(app.mailbox.code, TEAM_UPDATES, updates)


# These wait until the open bubble is closed, so they never cover an answer.
def show_waiting(app):
    if not app.problems.empty():
        say(app, app.problems.get())
    else:
        take(app.notices, lambda text: notice(app, text))


# One at a time, so one answer never covers another.
def show_answer(app):
    if not app.heard.empty():
        on_heard(app, app.heard.get())
    elif not app.drafts.empty():
        ask_for_text(app, *app.drafts.get())
    elif not app.replies.empty():
        say(app, app.replies.get())
    elif not is_open(card(app)):
        show_waiting(app)


# Worker results and mail become bubbles here, on the UI thread.
def show_news(app):
    if app.listening:
        take(app.hints, lambda text: listen_bubble(app, text))
    if is_awake(app) and not is_busy(app):
        show_answer(app)
    if is_free(app):
        take(app.greetings, lambda greeting: say_hello(app, *greeting))
    if app.greeted and not app.alert:
        take(app.mailbox.alerts, lambda message: start_alert(app, message))
    if app.greeted and is_free(app):
        show_next(app)


def move_duck(app):
    app.duck.paused = app.duck.sitting or is_open(card(app))
    area = duck_area(app.duck.x, app.duck.y)
    step(app.duck, area.left, area.right - DUCK_SIZE)
    frames = app.photos[(app.duck.action, app.duck.direction)]
    show(app.label, frames[frame_index(app.duck, len(frames))])
    place(app.root, app.duck.x, app.duck.y - jump(app))


def tick(app):
    if was_called(app.repo):
        wake(app)
    show_news(app)
    move_duck(app)
    app.root.after(TICK_MS, tick, app)


# Decisions made while offline go out once the duck is connected.
def share_waiting_decisions(app):
    app.mailbox.link.connected.wait()
    share_decisions(app.mailbox.ask, app.problems.put, app.mailbox.code)


# In the middle of the main monitor, on the taskbar.
def make_duck():
    area = work_area(0, 0)
    return Duck(x=(area.left + area.right - DUCK_SIZE) // 2, y=area.bottom - DUCK_SIZE)


def make_mailbox():
    user_id, code = whose()
    return (SoloMailbox if is_solo(code) else Mailbox)(user_id, code, saved_token())


def make_app():
    root = make_window()
    app = App(root, make_label(root), to_photos(load_animations()), make_duck(), None, make_mailbox(),
              require_repo())
    app.dialogue = make_dialogue(root, lambda: on_escape(app))
    MentionList(app.dialogue.entry, lambda: app.names)
    return app


def main(on_ready):
    app = make_app()
    bind_controls(app)
    on_ready()
    app.mailbox.start()
    in_thread(watch_pushes, app.mailbox, app.repo)
    in_thread(share_waiting_decisions, app)
    in_thread(greet, app)
    load_names(app)
    tick(app)
    app.root.mainloop()
