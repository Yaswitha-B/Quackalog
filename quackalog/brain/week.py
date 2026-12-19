from datetime import datetime, timedelta

from quackalog.brain.agent import complete
from quackalog.brain.context import section
from quackalog.brain.week_prompt import EXAMPLES, INSTRUCTIONS, request
from quackalog.core.clock import as_text, monday, week_start
from quackalog.core.settings import WEEK_TOKENS
from quackalog.duck.mail import sentence
from quackalog.journal.files import journals_dir, write_text
from quackalog.journal.journal import entries_on
from quackalog.network.logs import TEAM_UPDATES, log_entries
from quackalog.network.push_files import without_files
from quackalog.team.todos import all_todos, is_mine
from quackalog.team.whose import whose


def one_line(text):
    return " ".join(text.split())


def in_week(time, weeks_ago):
    return week_start(weeks_ago) <= time < week_start(weeks_ago - 1)


def done_line(todo):
    return todo["title"] if is_mine(todo) else f"{todo['title']} (by {todo['to_name']})"


def done_lines(code, weeks_ago):
    return [done_line(todo) for todo in all_todos(code)
            if todo["status"] == "done" and in_week(todo["changed"], weeks_ago)]


# Finished tasks are already under Done, so status messages are left out.
def update_lines(code, weeks_ago):
    return [one_line(sentence(without_files(update))) for update in log_entries(code, TEAM_UPDATES)
            if update["kind"] != "status" and in_week(update["time"], weeks_ago)]


def week_notes(code, weeks_ago):
    days = [monday(weeks_ago) + timedelta(days=number) for number in range(7)]
    return [entry["text"] for entry in entries_on(code, days)]


def note_lines(code, weeks_ago):
    notes = week_notes(code, weeks_ago)
    return [complete(INSTRUCTIONS, request(notes), EXAMPLES, max_tokens=WEEK_TOKENS, temperature=0)] if notes else []


# Finished tasks and team updates are listed as they are; the AI only sums up the notes.
def week_text(code, weeks_ago):
    parts = {
        "Done": done_lines(code, weeks_ago),
        "Team updates": update_lines(code, weeks_ago),
        "From your notes": note_lines(code, weeks_ago),
    }
    return "\n\n".join(section(title, lines) for title, lines in parts.items() if lines)


def week_file(code, weeks_ago):
    return journals_dir(code) / "weekly" / f"{monday(weeks_ago):%G-W%V}.md"


def save_week(code, weeks_ago):
    text = week_text(code, weeks_ago)
    if text:
        write_text(week_file(code, weeks_ago), text)
    return text


def is_final(saved):
    return saved.exists() and as_text(datetime.fromtimestamp(saved.stat().st_mtime)) >= week_start()


# Runs when the duck starts. A summary made during last week is made again, now that the week is over.
def finish_last_week():
    _, code = whose()
    if code and not is_final(week_file(code, 1)):
        save_week(code, weeks_ago=1)
