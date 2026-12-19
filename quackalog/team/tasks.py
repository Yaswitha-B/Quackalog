from quackalog.store.db import person_rows, team_rows
from quackalog.store.keys import person_key, task_prefix

UNFINISHED = {"open", "stuck"}


def tasks_for_me(user_id, code):
    return person_rows(person_key(user_id), task_prefix(code))


def tasks_i_gave(user_id, code):
    return team_rows(person_key(user_id), task_prefix(code))


# A task I gave myself is in both lists, so rows are kept once per key.
def all_tasks(user_id, code):
    rows = tasks_for_me(user_id, code) + tasks_i_gave(user_id, code)
    return list({row["sk"]: row for row in rows}.values())


def unfinished(rows):
    return [row for row in rows if row["status"] in UNFINISHED]
