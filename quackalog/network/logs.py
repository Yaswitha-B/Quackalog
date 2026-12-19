from quackalog.core.local_state import change_list, read_json, read_list, save_value

MESSAGES, TEAM_UPDATES, ALERTS = "messages", "team-updates", "alerts"
LOG_NAMES = (MESSAGES, TEAM_UPDATES, ALERTS)
NO_LOG = "tasks"  # a task is a to-do, so it is in no log
MAX_KEPT = 500


# Every message that reached this laptop, each marked seen or not. The team's table
# no longer has them, so without this file closing the duck would lose them.
def log_file(code):
    return f"log-{code}.json"


# Saved apart from the messages: `duck log` writes this file and the running duck
# writes the other, so neither can overwrite the other's changes.
def opened_file(code):
    return f"log-opened-{code}.json"


def is_alert(message):
    return message["kind"] == "alert" or (message["kind"], message["text"]) == ("status", "rejected")


def is_team_update(message):
    return message["kind"] == "push" or (message["kind"] == "status" and message["text"] != "stuck")


def log_of(message):
    if message["kind"] == "task":
        return NO_LOG
    if is_alert(message):
        return ALERTS
    return TEAM_UPDATES if is_team_update(message) else MESSAGES


# A task is the same message wherever it is answered: in its bubble or in the to-do panel.
def message_id(message):
    return message["task_id"] if message["kind"] == "task" else [message["from"], message["time"]]


def all_messages(code):
    return read_list(log_file(code))


def keep(code, message):
    change_list(log_file(code), lambda messages: [*messages, {**message, "seen": False}][-MAX_KEPT:])


def mark_seen(code, message):
    change_list(log_file(code), lambda messages: [
        {**other, "seen": other["seen"] or message_id(other) == message_id(message)} for other in messages])


def all_unseen(code):
    opened = read_json(opened_file(code))
    return [message for message in all_messages(code)
            if not message["seen"] and message["time"] > opened.get(log_of(message), "")]


def in_log(messages, name):
    return [message for message in messages if log_of(message) == name]


def log_entries(code, name):
    return in_log(all_messages(code), name)


def unseen(code, name):
    return in_log(all_unseen(code), name)


# Everything up to the newest entry shown counts as seen.
def mark_log_seen(code, name, entries):
    if entries:
        save_value(opened_file(code), name, max(entry["time"] for entry in entries))
