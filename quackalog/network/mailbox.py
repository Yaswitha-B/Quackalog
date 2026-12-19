import queue
import sys
import threading

from botocore.exceptions import BotoCoreError, ClientError

from quackalog.core.background import in_thread
from quackalog.git.git_info import require_repo
from quackalog.network.actions import status, task
from quackalog.network.link import Link
from quackalog.network.logs import all_messages, all_unseen, is_alert, keep, mark_seen
from quackalog.network.push_files import with_warning
from quackalog.store.db import delete, person_rows
from quackalog.store.keys import message_prefix, person_key
from quackalog.team.teams import member_names
from quackalog.team.todos import SELF, add_todo, new_todo, set_todo_status

AWS_ERRORS = (BotoCoreError, ClientError)
ROW_ONLY = {"pk", "sk", "expires"}
COLLECT_SECONDS = 8


def row_message(row):
    return {field: value for field, value in row.items() if field not in ROW_ONLY}


def sent_by(message):
    return message["from"], message["time"]


# Everything the duck window needs from the network. Messages come live, or from
# my mailbox in the team's table if I was offline; each is saved on this laptop
# first, then shown through `mail` or `alerts`, and marked seen once it is answered.
class Mailbox:
    def __init__(self, user_id, code):
        self.user_id = user_id
        self.code = code
        self.mail = queue.Queue()
        self.alerts = queue.Queue()
        self.seen = set()
        self.collected = threading.Event()
        self.link = Link(user_id, code, self.receive, self.collect)

    def start(self):
        self.seen.update(map(sent_by, all_messages(self.code)))
        in_thread(self.show, self.unanswered())
        self.link.start()

    def people(self):
        return {**member_names(self.code), self.user_id: "me"}

    def show(self, messages):
        for message in messages:
            inbox = self.alerts if is_alert(message) else self.mail
            inbox.put(with_warning(message, require_repo()))

    def receive(self, message):
        if sent_by(message) in self.seen:
            return
        self.seen.add(sent_by(message))
        named = {**message, "name": self.name_of(message["from"])}
        if named["kind"] == "task":
            add_todo(self.code, new_todo(named["text"], named["task_id"], **{"from": named["from"], "name": named["name"]}))
        if named["kind"] == "status":
            set_todo_status(self.code, named["task_id"], named["text"])
        keep(self.code, named)
        self.show([named])

    # A failed lookup must not lose the message or stop the link's thread.
    def name_of(self, user_id):
        try:
            return self.people()[user_id]
        except (*AWS_ERRORS, KeyError) as error:
            print(f"Name lookup failed: {error!r}", file=sys.stderr)
            return "A teammate"

    # Runs on every connect. A row is deleted only after it is saved here.
    def collect(self):
        try:
            for row in person_rows(person_key(self.user_id), message_prefix(self.code)):
                self.receive(row_message(row))
                delete(row["pk"], row["sk"])
        except AWS_ERRORS as error:
            print(f"Mailbox not emptied: {error!r}", file=sys.stderr)
        self.collected.set()

    # Gives up after a moment, so being offline doesn't hold up the duck.
    def wait_until_collected(self):
        self.collected.wait(COLLECT_SECONDS)

    def unanswered(self):
        return all_unseen(self.code)

    # False once `duck log` has shown it in a terminal.
    def is_unanswered(self, message):
        return sent_by(message) in map(sent_by, self.unanswered())

    def dismiss(self, message):
        mark_seen(self.code, message)

    # A task I gave was rejected, so I do it myself.
    def take_back(self, message):
        add_todo(self.code, new_todo(message["title"]))
        self.dismiss(message)

    def send(self, action):
        self.link.send(action)

    # A task I give is also kept here, so the to-do panel can show how it is going.
    def give_task(self, to, name, title):
        if to == self.user_id:
            add_todo(self.code, new_todo(title))
            return
        action = task(to, title)
        self.send(action)
        add_todo(self.code, new_todo(title, action["task_id"], to=to, to_name=name))

    # Sent first, so a task is never done here while its giver thinks it is open.
    def change_task(self, giver, task_id, title, new_status):
        if giver != SELF:
            self.send(status(giver, task_id, title, new_status))
        set_todo_status(self.code, task_id, new_status)
        self.dismiss({"kind": "task", "task_id": task_id})

    def answer_task(self, message, new_status):
        self.change_task(message["from"], message["task_id"], message["text"], new_status)

    def change_todo(self, todo, new_status):
        self.change_task(todo["from"], todo["id"], todo["title"], new_status)
