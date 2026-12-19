from quackalog.brain.context import clip, section
from quackalog.core.settings import WELCOME_ROWS
from quackalog.duck.mail import sentence
from quackalog.network.logs import unseen
from quackalog.team.todos import describe_todo, unfinished_todos

COUNTED = {"messages": "new message", "team-updates": "new team update"}


# Long lists are cut to the last few, and the rest are counted.
def brief(lines):
    hidden = len(lines) - WELCOME_ROWS
    return [*lines[-WELCOME_ROWS:], f"and {hidden} more"] if hidden > 0 else lines


def alert_lines(code):
    return [clip(sentence(alert)) for alert in unseen(code, "alerts")]


def todo_lines(code):
    return [clip(describe_todo(todo)) for todo in unfinished_todos(code)]


def count_text(count, thing):
    return f"{count} {thing}" if count == 1 else f"{count} {thing}s"


# "5 new messages · 3 new team updates", leaving out what there is none of.
def counts_line(code):
    counts = {thing: len(unseen(code, log)) for log, thing in COUNTED.items()}
    return " · ".join(count_text(count, thing) for thing, count in counts.items() if count)


# None when there is nothing to tell, so the duck just says hello.
def welcome_back(mailbox):
    mailbox.wait_until_collected()
    lists = {"Alerts": alert_lines(mailbox.code), "Your to-dos": todo_lines(mailbox.code)}
    parts = [section(title, brief(lines)) for title, lines in lists.items() if lines]
    parts += filter(None, [counts_line(mailbox.code)])
    return "\n\n".join(["Welcome back!", *parts]) if parts else None
