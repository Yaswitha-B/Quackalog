from quackalog.brain.respond import respond
from quackalog.network.commands import run_command


# Takes a few seconds (journal + model): call it off the UI thread.
# Messages to teammates are not for the brain or the journal.
def reply(text, mailbox):
    return run_command(mailbox, text) or respond(text)
