import sys
from typing import Literal

from pydantic import create_model
from strands import Agent

from quackalog.brain.model import make_model
from quackalog.team.teams import handle

TEAM_WORDS = {"team", "everyone", "everybody"}
ASKING_WORDS = {"tell", "ask", "let", "give", "get", "need", "want", "message", "send", "remind", "assign", "inform"}
INSTRUCTIONS = (
    "Sort what a developer says to their desk duck.\n"
    "kind is 'task' when they want the teammate to do some work, "
    "'message' when they only want the teammate told or asked something, "
    "and 'note' when they are thinking aloud, or asking the duck a question about a teammate.\n"
    "to is the teammate, or 'team' for everyone.\n"
    "text is what the teammate should read, short, using only the developer's own words, without the teammate's name.\n"
    "Examples, for a teammate called Sam:\n"
    "'Tell Sam to fix the login page' is a task for Sam: 'Fix the login page'\n"
    "'Give Sam the job of testing the form' is a task for Sam: 'Test the form'\n"
    "'Let Sam know I'll be late' is a message to Sam: 'I'll be late'\n"
    "'Ask Sam when the form will be ready' is a message to Sam: 'When will the form be ready?'\n"
    "'Sam fixed the login page yesterday' is a note\n"
    "'I told Sam about the bug' is a note\n"
    "'What did Sam do today?' is a note\n"
    "'What is the team doing?' is a note"
)


def words_in(text):
    return {word.strip(".,:;!?'\"").removesuffix("'s") for word in text.lower().split()}


# Cheap check, so the model only sorts text that names someone and asks for something.
def may_be_command(text, names):
    known = TEAM_WORDS | {name.lower().split()[0] for name in names}
    words = words_in(text)
    return bool(known & words) and bool(ASKING_WORDS & words)


def sort_text(text, names):
    choices = Literal[tuple([*map(handle, names), "team"])]
    shape = create_model("Sorted", kind=(Literal["task", "message", "note"], ...), to=(choices, ...), text=(str, ...))
    agent = Agent(model=make_model(temperature=0), system_prompt=INSTRUCTIONS, callback_handler=None)
    return agent(text, structured_output_model=shape).structured_output


def command_text(found):
    task = "task " if found.kind == "task" else ""
    return f"@{found.to} {task}{found.text}"


# "Tell Ravi to fix the login" becomes "@Ravi task Fix the login"; None when it is not for a teammate.
# If the model fails it is None too, so the words are still saved as a note.
def draft_command(text, names):
    if not may_be_command(text, names):
        return None
    try:
        found = sort_text(text, names)
    except Exception as error:
        print(f"No draft: {error!r}", file=sys.stderr)
        return None
    return None if found.kind == "note" else command_text(found)
