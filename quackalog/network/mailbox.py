import queue
import sys

from botocore.exceptions import BotoCoreError, ClientError

from quackalog.git.git_info import require_repo
from quackalog.network.actions import status
from quackalog.network.link import Link
from quackalog.network.push_files import with_warning
from quackalog.store.db import person_rows, set_field
from quackalog.store.keys import message_key, message_prefix, person_key, task_prefix
from quackalog.team.tasks import all_tasks, tasks_for_me, unfinished
from quackalog.team.teams import member_names

AWS_ERRORS = (BotoCoreError, ClientError)


# Everything the duck window needs from the network. Messages land in `mail`,
# live or (after being offline) from the unread rows read on every connect.
# A message stays unread until it is answered, so a missed bubble comes back.
class Mailbox:
    def __init__(self, user_id, code):
        self.user_id = user_id
        self.code = code
        self.mail = queue.Queue()
        self.seen = set()
        self.link = Link(user_id, code, self.receive, self.load_unread)

    def start(self):
        self.link.start()

    def people(self):
        return {**member_names(self.code), self.user_id: "me"}

    def receive(self, message):
        key = (message["from"], message["time"])
        if key in self.seen:
            return
        self.seen.add(key)
        if message["kind"] == "status" and message["from"] == self.user_id:
            self.mark_read(message)
        else:
            self.mail.put(with_warning(self.with_names(message), require_repo()))

    # A failed lookup must not lose the message or stop the link's thread.
    def with_names(self, message):
        try:
            return {**message, "name": self.people()[message["from"]], "title": self.title_of(message)}
        except (*AWS_ERRORS, KeyError) as error:
            print(f"Name lookup failed: {error!r}", file=sys.stderr)
            return {**message, "name": "A teammate", "title": "a task"}

    def title_of(self, message):
        if message["kind"] != "status":
            return message["text"]
        titles = {row["sk"]: row["title"] for row in all_tasks(self.user_id, self.code)}
        return titles[f"{task_prefix(self.code)}{message['task_id']}"]

    def load_unread(self):
        try:
            rows = person_rows(person_key(self.user_id), message_prefix(self.code))
        except AWS_ERRORS as error:
            print(f"Unread messages skipped: {error!r}", file=sys.stderr)
            return
        for row in rows:
            if not row["read"]:
                self.receive(row)

    # Puts my unfinished tasks in the mail again and says how many there are.
    def load_tasks(self):
        people = self.people()
        rows = unfinished(tasks_for_me(self.user_id, self.code))
        for row in rows:
            task_id = row["sk"].removeprefix(task_prefix(self.code))
            name = people.get(row["from"], "A teammate")
            self.mail.put({"kind": "task", "text": row["title"], "task_id": task_id, "name": name})
        return len(rows)

    # Tasks listed by load_tasks have no time: they are not message rows.
    def mark_read(self, message):
        if "time" not in message:
            return
        try:
            set_field(person_key(self.user_id), message_key(self.code, message["time"]), "read", True)
        except AWS_ERRORS as error:
            print(f"Mark read failed: {error!r}", file=sys.stderr)

    def send(self, action):
        self.link.send(action)

    def answer_task(self, message, new_status):
        self.send(status(self.user_id, message["task_id"], new_status))
        self.mark_read(message)
