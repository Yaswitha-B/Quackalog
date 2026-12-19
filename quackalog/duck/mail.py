SENTENCES = {
    "task": "Task from {name}: {text}",
    "status": "{name} marked \"{title}\" as {text}.",
    "chat": "{name}: {text}",
    "broadcast": "{name} to the team: {text}",
    "push": "{pusher} pushed {text}",
}

CAN_REPLY = {"chat", "broadcast"}


def sentence(message):
    return SENTENCES[message["kind"]].format(**message)


# Each button is (text, command, is it the main one).
def task_buttons(on_status, on_ok):
    return [("Reject", lambda: on_status("rejected"), False),
            ("Stuck", lambda: on_status("stuck"), False),
            ("Later", on_ok, False),
            ("Done", lambda: on_status("done"), True)]


def mail_buttons(message, on_status, on_reply, on_ok):
    if message["kind"] == "task":
        return task_buttons(on_status, on_ok)
    if message["kind"] in CAN_REPLY:
        return [("Reply", on_reply, False), ("OK", on_ok, True)]
    return [("OK", on_ok, True)]
