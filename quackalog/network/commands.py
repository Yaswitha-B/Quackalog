import re

from websockets.exceptions import WebSocketException

from quackalog.network.actions import TEAM, broadcast, chat
from quackalog.network.mailbox import AWS_ERRORS
from quackalog.team.teams import handle

# "@ravi lunch?", "@ravi task Add join screen", "@team task Pull main" or "@team alert We need this by 5"
COMMAND = re.compile(r"@(\S+)\s+(?:(task|alert)\s+)?(.+)", re.IGNORECASE | re.DOTALL)
SEND_ERRORS = (ConnectionError, WebSocketException, *AWS_ERRORS)
NOT_CONNECTED = "I can't reach your team right now, so nothing was sent. Try again in a moment?"


# An exact name wins; otherwise the start of a name is enough.
def find_people(word, people):
    names = {user_id: handle(name).lower() for user_id, name in people.items()}
    exact = [user_id for user_id, name in names.items() if name == word]
    return exact or [user_id for user_id, name in names.items() if name.startswith(word)]


def teammates(mailbox):
    return {user_id: name for user_id, name in mailbox.people().items() if user_id != mailbox.user_id}


def mention_names(mailbox):
    return [TEAM, *map(handle, mailbox.people().values())]


# A team task is one task per teammate, so each one is done, stuck or rejected on its own.
def to_team(mailbox, kind, body):
    if kind != "task":
        mailbox.send(broadcast(body, kind or "broadcast"))
        return
    for to, name in teammates(mailbox).items():
        mailbox.give_task(to, name, body)


def to_person(mailbox, kind, word, body):
    people = mailbox.people()
    found = find_people(word, people)
    if len(found) != 1:
        return f"I can't tell who @{word} is. Your team: {', '.join(people.values())}."
    if kind == "task":
        mailbox.give_task(found[0], people[found[0]], body)
    else:
        mailbox.send(chat(found[0], body, kind or "chat"))


def is_command(text):
    return COMMAND.fullmatch(text.strip()) is not None


# Returns what went wrong, or None when it was sent.
def run_command(mailbox, text):
    word, kind, body = COMMAND.fullmatch(text.strip()).groups()
    word, kind = word.lower().rstrip(",:"), kind and kind.lower()
    try:
        return to_team(mailbox, kind, body) if word == TEAM else to_person(mailbox, kind, word, body)
    except SEND_ERRORS as error:
        print(f"Send failed: {error!r}")
        return NOT_CONNECTED
