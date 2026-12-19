from quackalog.core.local_state import change_list, read_list


# Messages that reached this laptop but have not been answered yet. The team's
# table no longer has them, so without this file closing the duck would lose them.
def inbox_file(code):
    return f"inbox-{code}.json"


# A task answered from "My tasks" is the same message as its first bubble.
def message_id(message):
    return message["task_id"] if message["kind"] == "task" else [message["from"], message["time"]]


def without(messages, message):
    return [other for other in messages if message_id(other) != message_id(message)]


def waiting(code):
    return read_list(inbox_file(code))


def keep(code, message):
    change_list(inbox_file(code), lambda messages: without(messages, message) + [message])


def dismiss(code, message):
    change_list(inbox_file(code), lambda messages: without(messages, message))
