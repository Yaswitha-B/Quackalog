from quackalog.brain.agent import complete
from quackalog.core.settings import SUMMARY_EVERY
from quackalog.journal.journal import entries_after
from quackalog.store.db import get, put
from quackalog.store.keys import person_key, summary_key

INSTRUCTIONS = (
    "Update a project summary from a developer's notes. Keep goals, decisions and open problems. "
    "Use only what the notes say. Write at most four short sentences and nothing else."
)


def saved_summary(user_id, code):
    return get(person_key(user_id), summary_key(code)) or {}


def summarise(old_text, entries):
    notes = "\n".join(f"- {row['text']}" for row in entries)
    return complete(INSTRUCTIONS, f"Current summary:\n{old_text or '(none)'}\n\nNew notes:\n{notes}")


# A rolling summary keeps the prompt small however long the journal grows.
# `upto` is the last journal row it covers, so only newer rows are read next time.
def refresh_summary(user_id, code):
    old = saved_summary(user_id, code)
    entries = entries_after(user_id, code, old.get("upto"))
    if len(entries) >= SUMMARY_EVERY:
        text = summarise(old.get("text"), entries)
        put({"pk": person_key(user_id), "sk": summary_key(code), "text": text, "upto": entries[-1]["sk"]})
