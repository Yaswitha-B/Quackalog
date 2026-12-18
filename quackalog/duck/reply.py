from quackalog.brain.respond import respond


# Takes a few seconds (journal + model): call it off the UI thread.
def reply(text):
    return respond(text)
