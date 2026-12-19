import sys
from typing import Literal

from pydantic import create_model
from strands import Agent

from quackalog.brain.model import make_model
from quackalog.core.text import words_in
from quackalog.team.teams import handle

TEAM_WORDS = {"team", "everyone", "everybody"}
TRIES = {"turns": 3}  # a small model can keep giving answers that don't fit, so it stops after these
INSTRUCTIONS = (
    "Sort what a developer says to their desk duck.\n"
    "kind is 'task' when they want the teammate to do some work, "
    "'message' when they only want the teammate told or asked something, "
    "and 'note' when they are thinking aloud, or asking the duck a question about a teammate. "
    "When unsure, choose 'note'.\n"
    "to is the teammate, or 'team' for everyone.\n"
    "text is what the teammate should read, short, using only the developer's own words, without the teammate's name.\n"
    "Examples, for a teammate called Sam:\n"
    "'Tell Sam to fix the login page' is a task for Sam: 'Fix the login page'\n"
    "'Give Sam the job of testing the form' is a task for Sam: 'Test the form'\n"
    "'Let Sam know I'll be late' is a message to Sam: 'I'll be late'\n"
    "'Ask Sam when the form will be ready' is a message to Sam: 'When will the form be ready?'\n"
    "'Sam fixed the login page yesterday' is a note\n"
    "'I told Sam about the bug' is a note\n"
    "'Sam is away until Friday' is a note\n"
    "'The team chose the blue logo' is a note\n"
    "'Sam's change breaks mine, so I have to redo it' is a note\n"
    "'What did Sam do today?' is a note\n"
    "'What is the team doing?' is a note\n"
    "'Has Sam tested the form?' is a note\n"
    "'Does anyone on the team use Figma?' is a note"
)



# Who the text could be for. With nobody named, it is a note and the model is not asked.
def named_in(text, names):
    words = words_in(text)
    people = [handle(name) for name in names if name.lower().split()[0] in words]
    return people + ["team"] * bool(TEAM_WORDS & words)


def sort_text(text, named):
    choices = Literal[tuple(named)]
    shape = create_model("Sorted", kind=(Literal["task", "message", "note"], ...), to=(choices, ...), text=(str, ...))
    agent = Agent(model=make_model(temperature=0), system_prompt=INSTRUCTIONS, callback_handler=None)
    return agent(text, structured_output_model=shape, limits=TRIES).structured_output


def command_text(found):
    task = "task " if found.kind == "task" else ""
    return f"@{found.to} {task}{found.text}"


# "Tell Ravi to fix the login" becomes "@Ravi task Fix the login"; None when it is not for a teammate.
# If the model fails or gives up it is None too, so the words are still saved as a note.
def draft_command(text, names):
    named = named_in(text, names)
    if not named:
        return None
    try:
        found = sort_text(text, named)
    except Exception as error:
        print(f"No draft: {error!r}", file=sys.stderr)
        return None
    return command_text(found) if found and found.kind != "note" else None
