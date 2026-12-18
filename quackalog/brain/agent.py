from strands import Agent

from quackalog.brain.model import make_model

PERSONA = (
    "You are {duck}, a rubber duck that lives on a developer's screen. "
    "Listen, ask one good question when it helps, and keep answers short and friendly. "
    "Use the developer's journal below when it is relevant. If the journal doesn't say, say so."
)


def journal_text(entries):
    return "\n".join(f"- [{row['kind']}] {row['text']}" for row in entries) or "(empty)"


def system_prompt(duck_name, entries):
    return f"{PERSONA.format(duck=duck_name)}\n\nJournal, oldest first:\n{journal_text(entries)}"


def ask(duck_name, entries, text):
    agent = Agent(model=make_model(), system_prompt=system_prompt(duck_name, entries), callback_handler=None)
    return str(agent(text)).strip()
