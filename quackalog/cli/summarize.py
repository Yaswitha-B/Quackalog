from quackalog.brain.week import save_week
from quackalog.cli.brain_work import brain_work
from quackalog.team.whose import code_or_exit

NOTHING_DONE = "Nothing to sum up this week yet."


def summarize():
    text = brain_work("Summing up your week...", "Try again once that is fixed.", save_week, code_or_exit(), 0)
    print(text or NOTHING_DONE)
