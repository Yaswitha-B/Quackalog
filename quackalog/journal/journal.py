from datetime import datetime
from functools import partial

from quackalog.core.background import in_thread
from quackalog.core.settings import CONTEXT_ROWS
from quackalog.journal.files import daily_file, journaled_days, read_text, write_text

DECISION_WORDS = ("decided", "decision:", "we will", "let's go with")
BULLET = "- "


def is_decision(text):
    return text.lower().startswith(DECISION_WORDS)


# Days and times are the laptop's own, since a journal day is the writer's day.
def save_note(code, text):
    moment = datetime.now()
    line = f"{BULLET}{moment:%H:%M:%S} {' '.join(text.split())}\n"
    write_text(daily_file(code, moment.date()), line, mode="a")


# Only decisions leave the laptop, so teammates' ducks can read them. Sharing runs
# on its own thread, so being offline never costs a note or a reply.
def add_entry(ask_team, code, text):
    save_note(code, text)
    if is_decision(text):
        in_thread(partial(ask_team, "share_decision", text=text))


# Each note reads "10:52:31 what you said".
def raw_notes(code, day):
    lines = read_text(daily_file(code, day)).splitlines()
    return [line.removeprefix(BULLET) for line in lines if line.startswith(BULLET)]


def to_entry(day, note):
    time, _, text = note.partition(" ")
    return {"time": f"{day} {time}", "text": text}


def entries_on(code, days):
    return [to_entry(day, note) for day in days for note in raw_notes(code, day)]


def recent_entries(code):
    return entries_on(code, journaled_days(code)[-CONTEXT_ROWS:])[-CONTEXT_ROWS:]


def entries_after(code, after):
    return [entry for entry in entries_on(code, journaled_days(code)) if entry["time"] > (after or "")]
