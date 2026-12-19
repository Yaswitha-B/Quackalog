import sys

from quackalog.brain.respond import explain


# For commands that wait on the AI: says what it is doing, and turns a failure into one clear line.
def brain_work(doing, hint, work, *details):
    print(doing, file=sys.stderr)
    try:
        return work(*details)
    except Exception as error:
        sys.exit(f"Quack, {explain(error)} {hint}")
