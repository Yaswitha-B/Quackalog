import re
from datetime import datetime

from quackalog.core.settings import CONTEXT_ROWS
from quackalog.core.text import one_line
from quackalog.journal.files import daily_file, journaled_days, read_text, write_text

BULLET = "- "
KEY_WORD_LENGTH = 4


# Days and times are the laptop's own, since a journal day is the writer's day.
def save_note(code, text):
    moment = datetime.now()
    line = f"{BULLET}{moment:%H:%M:%S} {one_line(text)}\n"
    write_text(daily_file(code, moment.date()), line, mode="a")



# Each note reads "10:52:31 what you said".
def raw_notes(code, day):
    lines = read_text(daily_file(code, day)).splitlines()
    return [line.removeprefix(BULLET) for line in lines if line.startswith(BULLET)]


def to_entry(day, note):
    time, _, text = note.partition(" ")
    return {"time": f"{day} {time}", "text": text}


def entries_on(code, days):
    return [to_entry(day, note) for day in days for note in raw_notes(code, day)]


def all_entries(code):
    return entries_on(code, journaled_days(code))


def recent_entries(code):
    return entries_on(code, journaled_days(code)[-CONTEXT_ROWS:])[-CONTEXT_ROWS:]


# Short words such as "the" and "did" are in every note, so they say nothing about it.
def key_words(text):
    return {word for word in re.findall(r"\w+", text.lower()) if len(word) >= KEY_WORD_LENGTH}


# The notes that share the most words with `text`, oldest first, without the recent ones.
def matching_entries(code, text):
    wanted = key_words(text)
    older = [entry for entry in all_entries(code)[:-CONTEXT_ROWS] if wanted & key_words(entry["text"])]
    best = sorted(older, key=lambda entry: len(wanted & key_words(entry["text"])), reverse=True)[:CONTEXT_ROWS]
    return sorted(best, key=lambda entry: entry["time"])


def entries_after(code, after):
    return [entry for entry in all_entries(code) if entry["time"] > (after or "")]
