import secrets

from quackalog.core.local_state import change_list, read_list

SELF = "self"
UNFINISHED = {"open", "in progress", "stuck"}


def todos_file(code):
    return f"todos-{code}.json"


# `giver` is a user id and `giver_name` what to show; both are "self" for my own to-dos.
def new_todo(title, giver=SELF, giver_name=SELF, todo_id=None):
    return {"id": todo_id or secrets.token_hex(4), "title": title, "from": giver, "name": giver_name, "status": "open"}


# A task that arrives twice is kept once, with the status it already has.
def add_todo(code, todo):
    change_list(todos_file(code), lambda todos: todos + [todo] * all(old["id"] != todo["id"] for old in todos))


def set_todo_status(code, todo_id, status):
    change_list(todos_file(code),
                lambda todos: [{**todo, "status": status} if todo["id"] == todo_id else todo for todo in todos])


def unfinished_todos(code):
    return [todo for todo in read_list(todos_file(code)) if todo["status"] in UNFINISHED]


def describe_todo(todo):
    giver = SELF if todo["from"] == SELF else f"from {todo['name']}"
    return f"{todo['title']} ({todo['status']}, {giver})"
