import sys
import threading

from quackalog.core.local_state import change_list, read_list
from quackalog.core.text import clip
from quackalog.network.wire import Refused

WORDS = ("decided", "decision:", "let's go with")
SHARING = threading.Lock()
NOT_SHARED = "I couldn't share this decision with your team:\n\n{decision}\n\n{reason} It's still in your journal."


def is_decision(text):
    return text.lower().startswith(WORDS)


# Decisions the team has not got yet, kept in a file so being offline loses none.
def unshared_file(code):
    return f"decisions-{code}.json"


def queue_decision(code, text):
    change_list(unshared_file(code), lambda texts: [*texts, text])


# A refused decision would be refused every time, so the person is told instead of trying again.
def share_or_tell(ask_team, tell, text):
    try:
        ask_team("share_decision", text=text)
    except Refused as error:
        tell(NOT_SHARED.format(decision=clip(text), reason=error))


# One thread at a time, so no decision is sent twice. When the network fails, the rest wait for the next try.
def share_decisions(ask_team, tell, code):
    with SHARING:
        try:
            for text in read_list(unshared_file(code)):
                share_or_tell(ask_team, tell, text)
                change_list(unshared_file(code), lambda texts: texts[1:])
        except Exception as error:
            print(f"Decision not shared yet: {error!r}", file=sys.stderr)
