from quackalog.brain.agent import complete
from quackalog.core.local_state import read_json, write_json
from quackalog.core.settings import SUMMARY_EVERY
from quackalog.journal.journal import entries_after

INSTRUCTIONS = (
    "Update a project summary from a developer's notes. Keep goals, decisions and open problems. "
    "Use only what the notes say. Write at most four short sentences and nothing else."
)


def summary_file(code):
    return f"summary-{code}.json"


def saved_summary(code):
    return read_json(summary_file(code))


def summarise(old_text, entries):
    notes = "\n".join(f"- {row['text']}" for row in entries)
    return complete(INSTRUCTIONS, f"Current summary:\n{old_text or '(none)'}\n\nNew notes:\n{notes}")


# A rolling summary keeps the prompt small however long the journal grows.
# `upto` is the time of the last note it covers, so only newer notes are read next time.
def refresh_summary(code):
    old = saved_summary(code)
    entries = entries_after(code, old.get("upto"))
    if len(entries) >= SUMMARY_EVERY:
        text = summarise(old.get("text"), entries)
        write_json(summary_file(code), {"text": text, "upto": entries[-1]["time"]})
