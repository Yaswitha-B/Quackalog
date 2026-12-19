from quackalog.core.settings import WELCOME_ROWS
from quackalog.core.text import clip, count_text, last_few, one_line, section
from quackalog.network.logs import ALERTS, MESSAGES, TEAM_UPDATES, unseen
from quackalog.network.push_files import without_files
from quackalog.team.sentences import sentence
from quackalog.team.todos import describe_todo, unfinished_todos


def message_lines(messages):
    return [clip(one_line(sentence(without_files(message)))) for message in messages]


def todo_lines(code):
    return [clip(describe_todo(todo)) for todo in unfinished_todos(code)]


# Messages open one by one after the welcome, because each may need a reply.
def coming_next(code):
    count = len(unseen(code, MESSAGES))
    return [f"You have {count_text(count, 'new message')}, coming up next."] if count else []


# None when there is nothing to tell, so the duck just says hello.
def welcome_text(code, updates):
    lists = {"Alerts": message_lines(unseen(code, ALERTS)), "Your to-dos": todo_lines(code),
             "What your team did": message_lines(updates)}
    parts = [section(title, last_few(lines, WELCOME_ROWS)) for title, lines in lists.items() if lines]
    parts += coming_next(code)
    return "\n\n".join(["Welcome back!", *parts]) if parts else None


# The text, and the team updates it tells, so those don't each open a bubble too.
def welcome_back(mailbox):
    mailbox.wait_until_collected()
    updates = unseen(mailbox.code, TEAM_UPDATES)
    return welcome_text(mailbox.code, updates), updates
