from quackalog.core.background import in_thread
from quackalog.duck.app import card, close, over_network
from quackalog.duck.card import is_open, layout_card
from quackalog.duck.config import DUCK_SIZE, NAP_MINUTES
from quackalog.duck.menu import bind_menu, make_menu
from quackalog.duck.pointer import bind_pointer
from quackalog.duck.talk import cancel_listen, start_listen, start_typing, stop_listen
from quackalog.duck.todo_panel import TodoPanel
from quackalog.duck.window import duck_area, place
from quackalog.team.todos import all_todos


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
    app.root.deiconify()
    roam(app)


def nap(app):
    close(app)
    app.root.withdraw()
    app.root.after(NAP_MINUTES * 60 * 1000, wake, app)


def change_todo(app, todo, status):
    in_thread(over_network, app, app.mailbox.change_todo, todo, status)


def show_todos(app):
    if app.todos and app.todos.is_open():
        app.todos.lift()
    else:
        app.todos = TodoPanel(app.root, lambda: all_todos(app.mailbox.code),
                              lambda todo, status: change_todo(app, todo, status))


def menu_items(app):
    return [("Type to me", lambda: start_typing(app)),
            ("To-dos", lambda: show_todos(app)),
            ("", None),
            ("Sit here", lambda: sit_here(app)),
            ("Go to top", lambda: go_to_top(app)),
            (f"Nap {NAP_MINUTES} min", lambda: nap(app)),
            ("Roam", lambda: roam(app)),
            ("", None),
            ("Quit", app.root.destroy)]


def bind_controls(app):
    bind_pointer(app.label, lambda: on_click(app), lambda: start_typing(app), lambda x, y: move_to(app, x, y))
    bind_menu(app.label, make_menu(app.root, menu_items(app)))
