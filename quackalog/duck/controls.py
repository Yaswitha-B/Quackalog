from datetime import date

from quackalog.core.background import in_thread
from quackalog.core.local_state import duck_name_or_default, is_muted, save_muted
from quackalog.core.text import last_few
from quackalog.duck.app import card, close, over_network, show_list
from quackalog.duck.card import is_open, layout_card
from quackalog.duck.config import DUCK_SIZE, LOG_ROWS, NAP_MINUTES
from quackalog.duck.menu import bind_menu
from quackalog.duck.pointer import bind_pointer
from quackalog.duck.talk import cancel_listen, start_listen, start_typing, stop_listen
from quackalog.duck.todo_panel import TodoPanel
from quackalog.duck.window import duck_area, place
from quackalog.journal.journal import raw_notes
from quackalog.network.logs import MESSAGES, TEAM_UPDATES, log_entries, mark_log_seen
from quackalog.team.sentences import log_line
from quackalog.team.todos import add_todo, clear_finished, listed_todos, new_todo

NO_NOTES = "No notes yet. Click me and tell me what you're working on."
HELP = ["Click me to talk, and again when you've finished. Esc cancels.",
        "Double-click me to type. Ctrl+Enter sends.",
        "Message someone: @ravi lunch? Or everyone: @team lunch?",
        "Give a task: @ravi task Add the join screen",
        "Something urgent: @ravi alert The site is down",
        "Your own to-do: @me task Write the docs",
        "Or just say it: tell Ravi to add the join screen.",
        "Drag me anywhere. Roam sends me walking again."]


def on_click(app):
    if app.listening:
        stop_listen(app)
    elif is_open(card(app)):
        close(app)
    else:
        start_listen(app)


def on_escape(app):
    if app.listening:
        cancel_listen(app)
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
    app.duck.y = duck_area(app.duck.x, app.duck.y).bottom - DUCK_SIZE


def go_to_top(app):
    move_to(app, app.duck.x, duck_area(app.duck.x, app.duck.y).top)


def wake(app):
    if app.nap_timer:
        app.root.after_cancel(app.nap_timer)
        app.nap_timer = ""
    app.root.deiconify()
    app.root.lift()


def nap(app):
    close(app)
    app.root.withdraw()
    app.nap_timer = app.root.after(NAP_MINUTES * 60 * 1000, wake, app)


def toggle_mute():
    save_muted(not is_muted())


def show_journal(app):
    notes = raw_notes(app.mailbox.code, date.today())
    show_list(app, "Your journal today", notes or [NO_NOTES])


def show_log(app, title, name):
    entries = log_entries(app.mailbox.code, name)
    lines = [log_line(entry) for entry in entries]
    show_list(app, title, last_few(lines, LOG_ROWS) or ["Nothing yet."])
    mark_log_seen(app.mailbox.code, name, entries)


def show_help(app):
    show_list(app, f"How to talk to {duck_name_or_default()}", HELP)


def change_todo(app, todo, status):
    in_thread(over_network, app, app.mailbox.change_todo, todo, status)


def show_todos(app):
    if app.todos and app.todos.is_open():
        app.todos.lift()
    else:
        code = app.mailbox.code
        app.todos = TodoPanel(app.root, read_todos=lambda: listed_todos(code),
                              on_status=lambda todo, status: change_todo(app, todo, status),
                              on_add=lambda title: add_todo(code, new_todo(title)),
                              on_clear=lambda: clear_finished(code))


def menu_items(app):
    return [("Talk to me", lambda: start_listen(app)),
            ("Type to me", lambda: start_typing(app)),
            ("", None),
            ("To-dos", lambda: show_todos(app)),
            ("Journal", lambda: show_journal(app)),
            ("Messages", lambda: show_log(app, "Messages", MESSAGES)),
            ("Team updates", lambda: show_log(app, "Team updates", TEAM_UPDATES)),
            ("", None),
            ("Sit here", lambda: sit_here(app)),
            ("Go to top", lambda: go_to_top(app)),
            (f"Nap {NAP_MINUTES} min", lambda: nap(app)),
            ("Roam", lambda: roam(app)),
            ("Unmute" if is_muted() else "Mute", toggle_mute),
            ("", None),
            ("Help", lambda: show_help(app)),
            ("Quit", app.root.destroy)]


def bind_controls(app):
    bind_pointer(app.label, lambda: on_click(app), lambda: start_typing(app), lambda x, y: move_to(app, x, y))
    bind_menu(app.label, lambda: menu_items(app))
