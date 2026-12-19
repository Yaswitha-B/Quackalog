from quackalog.brain.context import clip, section
from quackalog.core.background import in_parallel
from quackalog.core.local_state import save_open_time, saved_open_time
from quackalog.core.settings import WELCOME_ROWS
from quackalog.duck.mail import sentence
from quackalog.git.changes import uncommitted_files
from quackalog.journal.journal import now, recent_entries
from quackalog.network.push_files import without_files
from quackalog.store.db import team_rows
from quackalog.store.keys import DECISION, decision_key, id_after, person_key, repo_key
from quackalog.team.todos import describe_todo, unfinished_todos

TEAM_NEWS = {"broadcast", "status"}
NOTHING_NEW = "Nothing new from your team, and nothing left pending."


# Long lists are cut to the last few, and the rest are counted.
def brief(rows, to_line):
    lines = in_parallel(lambda row: clip(" ".join(to_line(row).split())), rows[-WELCOME_ROWS:])
    hidden = len(rows) - len(lines)
    return [*lines, f"and {hidden} more"] if hidden else lines


# Chats and new tasks are left out: they wait in the mail with their own buttons.
def team_news(mailbox):
    news = [message for message in mailbox.unanswered() if message["kind"] in TEAM_NEWS]
    return brief(news, lambda message: sentence(without_files(message)))


def is_new_from_team(row, mailbox, since):
    return row["gsi_sk"] > decision_key(since) and row["pk"] != person_key(mailbox.user_id)


def team_decisions(mailbox, since):
    people = mailbox.people()
    rows = [row for row in team_rows(repo_key(mailbox.code), DECISION) if is_new_from_team(row, mailbox, since)]
    return brief(rows, lambda row: f"{people[id_after(row['pk'])]}: {row['text']}")


def my_tasks(mailbox):
    return brief(unfinished_todos(mailbox.code), describe_todo)


def my_last_note(mailbox):
    return brief(recent_entries(mailbox.user_id, mailbox.code)[-1:], lambda row: row["text"])


def summary(mailbox, repo_root, since):
    mailbox.wait_until_collected()
    sections = {
        "Your team did": lambda: team_news(mailbox),
        "Your team decided": lambda: team_decisions(mailbox, since),
        "Your unfinished tasks": lambda: my_tasks(mailbox),
        "Files you haven't committed": lambda: brief(uncommitted_files(repo_root), str),
        "The last thing you told me": lambda: my_last_note(mailbox),
    }
    lines_found = in_parallel(lambda read: read(), sections.values())
    found = [section(title, lines) for title, lines in zip(sections, lines_found) if lines]
    return "\n\n".join(["Welcome back!", *(found or [NOTHING_NEW])])


# None the first time in a repo. The time is saved only after reading, so a failed read loses no news.
def welcome_back(mailbox, repo_root):
    since, opened = saved_open_time(repo_root), now()
    text = summary(mailbox, repo_root, since) if since else None
    save_open_time(repo_root, opened)
    return text
