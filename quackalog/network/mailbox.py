import queue
import sys
import threading

from quackalog.core.background import in_thread
from quackalog.git.git_info import require_repo
from quackalog.network.actions import status, task
from quackalog.network.link import Link
from quackalog.network.logs import all_messages, all_unseen, is_alert, keep, mark_seen
from quackalog.network.push_files import with_warning
from quackalog.network.wire import NETWORK_ERRORS
from quackalog.team.teams import member_names
from quackalog.team.todos import SELF, add_todo, new_todo, set_todo_status

COLLECT_SECONDS = 8


def sent_by(message):
    return message["from"], message["time"]


# Everything the duck window needs from the network. Messages come live, or from
# the team's mailbox if I was offline. Each is saved on this laptop, confirmed so the
# mailbox can delete it, shown through `mail` or `alerts`, and marked seen once answered.
class Mailbox:
    def __init__(self, user_id, code, token):
        self.user_id = user_id
        self.code = code
        self.mail = queue.Queue()
        self.alerts = queue.Queue()
        self.seen = set()
        self.saving = threading.Lock()
        self.collected = threading.Event()
        self.link = Link(user_id, token, code, self.receive_live, self.collect)

    def start(self):
        self.seen.update(map(sent_by, all_messages(self.code)))
        in_thread(self.show, self.unanswered())
        self.link.start()

    def people(self):
        return {**member_names(self.ask), self.user_id: "me"}

    def show(self, messages):
        for message in messages:
            inbox = self.alerts if is_alert(message) else self.mail
            inbox.put(with_warning(message, require_repo()))

    # The same message can come live and from the mailbox at once, so only one thread saves at a time.
    def receive(self, message):
        with self.saving:
            if sent_by(message) not in self.seen:
                self.save(message)

    def save(self, message):
        self.seen.add(sent_by(message))
        if message["kind"] == "task":
            add_todo(self.code, new_todo(message["text"], message["task_id"], **{"from": message["from"], "name": message["name"]}))
        if message["kind"] == "status":
            set_todo_status(self.code, message["task_id"], message["text"])
        keep(self.code, message)
        self.show([message])

    def receive_all(self, messages):
        for message in messages:
            self.receive(message)
        self.confirm(messages)

    def confirm(self, messages):
        self.ask("collected", times=[message["time"] for message in messages])

    # Confirmed on another thread, because the answer comes in on the link's own.
    def receive_live(self, message):
        self.receive(message)
        in_thread(self.try_to_confirm, message)

    # If this fails, the message comes again on the next connect and is confirmed then.
    def try_to_confirm(self, message):
        try:
            self.confirm([message])
        except NETWORK_ERRORS as error:
            print(f"Message not confirmed: {error!r}", file=sys.stderr)

    # Runs on every connect. The mailbox comes in batches, and each is deleted only after it is saved here.
    def collect(self):
        try:
            while messages := self.ask("waiting"):
                self.receive_all(messages)
        except NETWORK_ERRORS as error:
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

    def ask(self, do, **details):
        return self.link.ask(do, **details)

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
