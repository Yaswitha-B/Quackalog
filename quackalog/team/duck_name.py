import sys

from quackalog.core.local_state import save_duck_name, saved_duck_name, saved_token
from quackalog.core.settings import DEFAULT_DUCK_NAME
from quackalog.network.wire import ask_once
from quackalog.team.ask import ask
from quackalog.team.online import online_or_exit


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
    online_or_exit(store_duck_name, duck_name)
    print(f"Your duck is now called {duck_name}.")
