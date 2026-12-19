import sys

from quackalog.brain.agent import ask
from quackalog.brain.context import build_context, latest_commits
from quackalog.brain.model import warm_up
from quackalog.brain.summary import refresh_summary
from quackalog.core.background import in_thread
from quackalog.core.local_state import duck_name_or_default
from quackalog.journal.decisions import is_decision, queue_decision, share_decisions
from quackalog.journal.journal import save_note
from quackalog.team.solo import is_solo
from quackalog.team.whose import whose

NOTE_SAVED = "Your note is saved."
SHARED = "\n\nI'm sharing that decision with your team."


def explain(error):
    if isinstance(error, FileNotFoundError):
        return "Ollama isn't installed. Get it from ollama.com, then run: duck setup-brain."
    if isinstance(error, ConnectionError):
        return "Ollama isn't running and I couldn't start it."
    if getattr(error, "status_code", None) == 404:
        return "my model isn't downloaded yet. Run: duck setup-brain."
    return f"my brain hit a problem ({type(error).__name__})."


# Run when the duck starts, so the first answer doesn't wait for GitHub or the model to load.
def get_ready():
    latest_commits()
    warm_up()


# Every note stays on the laptop. Only a decision is also shared, on its own thread, and the person is told.
def save_thought(ask_team, tell, code, text):
    save_note(code, text)
    if is_solo(code) or not is_decision(text):
        return ""
    queue_decision(code, text)
    in_thread(share_decisions, ask_team, tell, code)
    return SHARED


# Called by the duck for each message. The context is read first, so it holds only earlier notes.
def respond(ask_team, tell, text):
    user_id, code = whose()
    context = build_context(ask_team, user_id, code, text)
    shared = save_thought(ask_team, tell, code, text)
    try:
        answer = ask(duck_name_or_default(), context, text)
    except Exception as error:  # the duck should never crash because the model is down
        print(f"Brain failed: {error!r}", file=sys.stderr)
        return f"Quack, {explain(error)} {NOTE_SAVED}{shared}"
    in_thread(refresh_summary, code)
    return answer + shared
