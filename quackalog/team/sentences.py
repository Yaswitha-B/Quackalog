from quackalog.core.clock import local_text
from quackalog.network.actions import TEAM
from quackalog.network.push_files import without_files

SENTENCES = {
    "task": "Task from {name}: {text}",
    "status": "{name} (@{audience}): \"{title}\" is {text}.",
}
MESSAGE = "{name} (@{audience}): {text}"


def audience(message):
    return TEAM if message["kind"] == "broadcast" or message.get("to") == TEAM else "you"


# How a message from a teammate reads, in a bubble and in a log.
def sentence(message):
    return SENTENCES.get(message["kind"], MESSAGE).format(**message, audience=audience(message))


def log_line(entry):
    return f"{local_text(entry['time'])}   {sentence(without_files(entry))}"
