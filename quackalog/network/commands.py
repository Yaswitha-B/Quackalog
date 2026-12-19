import re

from websockets.exceptions import WebSocketException

from quackalog.network.actions import TEAM, broadcast, chat, task
from quackalog.network.mailbox import AWS_ERRORS

# "@ravi lunch?", "@team pushed it" or "task @ravi Add join screen"
COMMAND = re.compile(r"(task\s+)?@(\S+)\s+(.+)", re.IGNORECASE | re.DOTALL)
SEND_ERRORS = (ConnectionError, WebSocketException, *AWS_ERRORS)
NOT_CONNECTED = "I can't reach your team right now, so nothing was sent. Try again in a moment?"


def squash(name):
    return "".join(name.lower().split())


# An exact name wins; otherwise the start of a name is enough.
def find_people(word, people):
    names = {user_id: squash(name) for user_id, name in people.items()}
    exact = [user_id for user_id, name in names.items() if name == word]
    return exact or [user_id for user_id, name in names.items() if name.startswith(word)]


def not_one_person(word, people):
    return f"I can't tell who @{word} is. Your team: {', '.join(people.values())}."


def to_person(mailbox, is_task, word, body):
    people = mailbox.people()
    found = find_people(word, people)
    if len(found) != 1:
        return not_one_person(word, people)
    to, name = found[0], people[found[0]]
    if is_task and to == mailbox.user_id:
        mailbox.add_own_task(body)
        return f"Added to your to-dos: {body}"
    mailbox.send(task(to, body) if is_task else chat(to, body))
    return f"Task given to {name}: {body}" if is_task else f"Sent to {name}."


def to_team(mailbox, body):
    mailbox.send(broadcast(body))
    return "Sent to the team."


# Returns what the duck should say, or None when the text isn't a command.
def run_command(mailbox, text):
    match = COMMAND.fullmatch(text.strip())
    if match is None:
        return None
    is_task, word, body = match[1], match[2].lower().rstrip(",:"), match[3]
    try:
        if word == TEAM and not is_task:
            return to_team(mailbox, body)
        return to_person(mailbox, is_task, word, body)
    except SEND_ERRORS as error:
        print(f"Send failed: {error!r}")
        return NOT_CONNECTED
