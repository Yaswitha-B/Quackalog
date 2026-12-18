from pathlib import Path

from quackalog.brain.agent import ask
from quackalog.core.local_state import saved_duck_name, saved_repo_code, saved_user_id
from quackalog.git.git_info import find_repo_root
from quackalog.journal.journal import add_entry, recent_entries

NO_BRAIN = "Quack... my brain isn't reachable right now ({error}). I saved your note anyway."


# Called by the duck for each message: save it to the journal, then answer from the journal.
def respond(text):
    user_id = saved_user_id()
    code = saved_repo_code(find_repo_root(Path.cwd()))
    add_entry(user_id, code, text)
    try:
        return ask(saved_duck_name(), recent_entries(user_id, code), text)
    except Exception as error:  # the duck should never crash because the model is down
        return NO_BRAIN.format(error=type(error).__name__)
