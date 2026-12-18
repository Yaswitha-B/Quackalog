import sys

from quackalog.core.local_state import save_duck_name, saved_duck_name, saved_user_id
from quackalog.core.settings import DEFAULT_DUCK_NAME
from quackalog.store.db import set_field
from quackalog.store.keys import PROFILE, person_key
from quackalog.team.ask import ask


# The name lives on the profile (shared) and in ~/.quackalog (fast, offline).
def store_duck_name(user_id, duck_name):
    set_field(person_key(user_id), PROFILE, "duck_name", duck_name)
    save_duck_name(duck_name)


def ensure_duck_name(user_id):
    if not saved_duck_name():
        store_duck_name(user_id, ask("Name your duck", DEFAULT_DUCK_NAME))


def rename_duck(duck_name):
    user_id = saved_user_id()
    if user_id is None:
        sys.exit("Run duck init first.")
    store_duck_name(user_id, duck_name)
    print(f"Your duck is now called {duck_name}.")
