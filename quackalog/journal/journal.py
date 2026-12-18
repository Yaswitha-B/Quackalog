from datetime import datetime, timezone

from quackalog.core.settings import JOURNAL_CONTEXT
from quackalog.store.db import newest_person_rows, put
from quackalog.store.keys import decision_key, journal_prefix, person_key, repo_key

DECISION_WORDS = ("decided", "decision:", "we will", "let's go with")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def kind_of(text):
    return "decision" if text.lower().startswith(DECISION_WORDS) else "thought"


# Decisions also go on the team index, so teammates' "welcome back" can see them.
def entry(user_id, code, text, time):
    item = {"pk": person_key(user_id), "sk": f"{journal_prefix(code)}{time}", "text": text, "kind": kind_of(text)}
    if item["kind"] == "decision":
        item.update(gsi_pk=repo_key(code), gsi_sk=decision_key(time))
    return item


def add_entry(user_id, code, text):
    put(entry(user_id, code, text, now()))


def recent_entries(user_id, code):
    rows = newest_person_rows(person_key(user_id), journal_prefix(code), JOURNAL_CONTEXT)
    return list(reversed(rows))
