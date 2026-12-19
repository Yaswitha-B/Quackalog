import secrets

from quackalog.core.clock import now
from quackalog.core.local_state import change_list, read_list

SELF = "self"
UNFINISHED = {"open", "in progress", "stuck"}

# How each saved status reads on screen.
STATUS_LABELS = {"open": "not started", "in progress": "in progress", "stuck": "stuck", "done": "done",
                 "rejected": "rejected"}


def todos_file(code):
    return f"todos-{code}.json"


# `from` and `to` are user ids, `name` and `to_name` what to show for them. Each is "self" when it is me.
def new_todo(title, todo_id=None, **people):
    me = {"from": SELF, "name": SELF, "to": SELF, "to_name": SELF}
    return {"id": todo_id or secrets.token_hex(4), "title": title, **me, **people, "status": "open", "changed": now()}


def is_mine(todo):
    return todo["to"] == SELF


def all_todos(code):
    return read_list(todos_file(code))


# A task that arrives twice is kept once, with the status it already has.
def add_todo(code, todo):
    change_list(todos_file(code), lambda todos: todos + [todo] * all(old["id"] != todo["id"] for old in todos))


def set_todo_status(code, todo_id, status):
    change = {"status": status, "changed": now()}
    change_list(todos_file(code),
                lambda todos: [{**todo, **change} if todo["id"] == todo_id else todo for todo in todos])


# Cleared to-dos leave the list but stay in the file, because `duck summarize` still counts them.
def clear_finished(code):
    change_list(todos_file(code), lambda todos: [
        todo if todo["status"] in UNFINISHED else {**todo, "cleared": True} for todo in todos])


def listed_todos(code):
    return [todo for todo in all_todos(code) if not todo.get("cleared")]


def unfinished_todos(code):
    return [todo for todo in all_todos(code) if is_mine(todo) and todo["status"] in UNFINISHED]


def describe_todo(todo):
    giver = SELF if todo["from"] == SELF else f"from {todo['name']}"
    return f"{todo['title']} ({STATUS_LABELS[todo['status']]}, {giver})"
