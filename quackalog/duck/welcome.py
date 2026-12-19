from quackalog.core.settings import WELCOME_ROWS
from quackalog.core.text import clip, count_text, last_few, section
from quackalog.network.logs import unseen
from quackalog.team.sentences import sentence
from quackalog.team.todos import describe_todo, unfinished_todos

COUNTED = {"messages": "new message", "team-updates": "new team update"}



def alert_lines(code):
    return [clip(sentence(alert)) for alert in unseen(code, "alerts")]


def todo_lines(code):
    return [clip(describe_todo(todo)) for todo in unfinished_todos(code)]



# "5 new messages · 3 new team updates", leaving out what there is none of.
def counts_line(code):
    counts = {thing: len(unseen(code, log)) for log, thing in COUNTED.items()}
    return " · ".join(count_text(count, thing) for thing, count in counts.items() if count)


# None when there is nothing to tell, so the duck just says hello.
def welcome_back(mailbox):
    mailbox.wait_until_collected()
    lists = {"Alerts": alert_lines(mailbox.code), "Your to-dos": todo_lines(mailbox.code)}
    parts = [section(title, last_few(lines, WELCOME_ROWS)) for title, lines in lists.items() if lines]
    parts += filter(None, [counts_line(mailbox.code)])
    return "\n\n".join(["Welcome back!", *parts]) if parts else None
