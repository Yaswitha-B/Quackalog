import sys

from quackalog.core.local_state import save_duck_name, saved_duck_name, saved_token
from quackalog.core.settings import DEFAULT_DUCK_NAME
from quackalog.network.wire import ask_once
from quackalog.team.ask import ask


# The name lives on the profile (shared) and in ~/.quackalog (fast, offline).
def store_duck_name(duck_name):
    ask_once("name_duck", duck_name=duck_name)
    save_duck_name(duck_name)


def ensure_duck_name():
    if not saved_duck_name():
        store_duck_name(ask("Name your duck", DEFAULT_DUCK_NAME))


def rename_duck(duck_name):
    if not saved_token():
        sys.exit("Run duck init first.")
    store_duck_name(duck_name)
    print(f"Your duck is now called {duck_name}.")
