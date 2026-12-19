from quackalog.brain.journal_prompt import message

INSTRUCTIONS = (
    "You sum up a developer's week from their notes, speaking to them as 'you'. "
    "Keep decisions and open problems. Say only what the notes say: never guess a cause, result or next step. "
    "Write at most four short sentences and nothing else."
)


def request(notes):
    return f"This week's notes ({len(notes)}):\n" + "\n".join(notes)


EXAMPLES = [
    message("user", request(["not sure if the settings page needs a save button"])),
    message("assistant", "You wondered whether the settings page needs a save button, and haven't decided yet."),
    message("user", request([
        "the search bug is back",
        "it only happens with empty results",
        "decided to ship without filters, not enough time",
        "Meera wants dark mode",
    ])),
    message("assistant",
            "The search bug came back, and you found it only happens with empty results. "
            "You decided to ship without filters because there isn't enough time. Meera asked for dark mode."),
]
