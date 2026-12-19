import secrets

from quackalog.core.local_state import change_list, read_list

SELF = "self"
UNFINISHED = {"open", "in progress", "stuck"}


def todos_file(code):
    return f"todos-{code}.json"


# `from` and `to` are user ids, `name` and `to_name` what to show for them. Each is "self" when it is me.
def new_todo(title, todo_id=None, **people):
    me = {"from": SELF, "name": SELF, "to": SELF, "to_name": SELF}
    return {"id": todo_id or secrets.token_hex(4), "title": title, **me, **people, "status": "open"}


def is_mine(todo):
    return todo["to"] == SELF


def all_todos(code):
    return read_list(todos_file(code))


# A task that arrives twice is kept once, with the status it already has.
def add_todo(code, todo):
    change_list(todos_file(code), lambda todos: todos + [todo] * all(old["id"] != todo["id"] for old in todos))


def set_todo_status(code, todo_id, status):
    change_list(todos_file(code),
                lambda todos: [{**todo, "status": status} if todo["id"] == todo_id else todo for todo in todos])


def unfinished_todos(code):
    return [todo for todo in all_todos(code) if is_mine(todo) and todo["status"] in UNFINISHED]


def describe_todo(todo):
    giver = SELF if todo["from"] == SELF else f"from {todo['name']}"
    return f"{todo['title']} ({todo['status']}, {giver})"
