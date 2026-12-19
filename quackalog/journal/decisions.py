import sys
import threading

from quackalog.core.local_state import change_list, read_list

WORDS = ("decided", "decision:", "let's go with")
SHARING = threading.Lock()


def is_decision(text):
    return text.lower().startswith(WORDS)


# Decisions the team has not got yet, kept in a file so being offline loses none.
def unshared_file(code):
    return f"decisions-{code}.json"


def queue_decision(code, text):
    change_list(unshared_file(code), lambda texts: [*texts, text])


# One thread at a time, so no decision is sent twice. What fails waits for the next try.
def share_decisions(ask_team, code):
    with SHARING:
        try:
            for text in read_list(unshared_file(code)):
                ask_team("share_decision", text=text)
                change_list(unshared_file(code), lambda texts: texts[1:])
        except Exception as error:
            print(f"Decision not shared yet: {error!r}", file=sys.stderr)
