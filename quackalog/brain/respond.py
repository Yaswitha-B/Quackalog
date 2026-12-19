import sys
import threading

from quackalog.brain.agent import ask
from quackalog.brain.context import build_context
from quackalog.brain.model import warm_up
from quackalog.brain.summary import refresh_summary
from quackalog.core.local_state import saved_duck_name, saved_repo_code, saved_user_id
from quackalog.core.settings import DEFAULT_DUCK_NAME
from quackalog.git.git_info import require_repo
from quackalog.journal.journal import add_entry

NOTE_SAVED = "Your note is saved."


def explain(error):
    if isinstance(error, FileNotFoundError):
        return "Ollama isn't installed. Get it from ollama.com, then run: duck setup-brain"
    if isinstance(error, ConnectionError):
        return "Ollama isn't running and I couldn't start it."
    if getattr(error, "status_code", None) == 404:
        return "my model isn't downloaded yet. Run: duck setup-brain"
    return f"my brain hit a problem ({type(error).__name__})."


def whose():
    return saved_user_id(), saved_repo_code(require_repo())


# Run when the duck starts, so the first answer doesn't wait for AWS, GitHub or the model to load.
def get_ready():
    build_context(*whose())
    warm_up()


# Called by the duck for each message. The context is read first, so it holds only earlier notes.
def respond(text):
    user_id, code = whose()
    context = build_context(user_id, code)
    add_entry(user_id, code, text)
    try:
        answer = ask(saved_duck_name() or DEFAULT_DUCK_NAME, context, text)
    except Exception as error:  # the duck should never crash because the model is down
        print(f"Brain failed: {error!r}", file=sys.stderr)
        return f"Quack, {explain(error)} {NOTE_SAVED}"
    threading.Thread(target=refresh_summary, args=(user_id, code), daemon=True).start()
    return answer
