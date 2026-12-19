from strands import Agent

from quackalog.brain.model import make_model

PERSONA = (
    "You are {duck}, a rubber duck that lives on a developer's screen. "
    "You are talking to that developer: call them 'you'. "
    "Answer in one to three short, friendly sentences. Ask one good question when it helps. "
    "Use only the facts below about the project. If they don't say, say you don't know."
)


def complete(system_prompt, text):
    agent = Agent(model=make_model(), system_prompt=system_prompt, callback_handler=None)
    return str(agent(text)).strip()


def ask(duck_name, context, text):
    return complete(f"{PERSONA.format(duck=duck_name)}\n\n{context}", text)
