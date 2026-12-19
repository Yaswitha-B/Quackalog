from quackalog.network.actions import TEAM
from quackalog.network.logs import is_alert

SENTENCES = {
    "task": "Task from {name}: {text}",
    "status": "{name} (@{audience}): \"{title}\" is {text}.",
}
MESSAGE = "{name} (@{audience}): {text}"


def audience(message):
    return TEAM if message["kind"] == "broadcast" or message.get("to") == TEAM else "you"


def sentence(message):
    return SENTENCES.get(message["kind"], MESSAGE).format(**message, audience=audience(message))


def heading(message):
    return "alert" if is_alert(message) else ""


# Each button is (text, command, is it the main one).
def task_buttons(on_status, on_ok):
    return [("Reject", lambda: on_status("rejected"), False),
            ("Stuck", lambda: on_status("stuck"), False),
            ("Later", on_ok, False),
            ("Done", lambda: on_status("done"), True)]


def mail_buttons(message, on_status, on_reply, on_ok, on_add):
    ok = ("OK", on_ok, True)
    if message["kind"] == "task":
        return task_buttons(on_status, on_ok)
    if message["kind"] == "status":
        return [("Add to my to-do", on_add, False), ok] if is_alert(message) else [ok]
    return [("Reply", on_reply, False), ok]
