import argparse
import sys
from datetime import date, datetime

from quackalog.brain.refine import refined_day
from quackalog.brain.respond import explain
from quackalog.core.local_state import duck_name_or_default
from quackalog.journal.journal import raw_notes
from quackalog.team.whose import whose

DATE_HINT = "Dates are YYYY-MM-DD, like 2026-12-18."


def journal_day(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(DATE_HINT)


JOURNAL_ARGUMENTS = {
    "day": {"nargs": "?", "type": journal_day, "metavar": "YYYY-MM-DD", "help": f"The day to show, or today. {DATE_HINT}"},
    "-r": {"dest": "raw", "action": "store_true", "help": "Show the raw notes, just as you said them."},
}


def refined_or_exit(code, day):
    print("Writing your journal...", file=sys.stderr)
    try:
        return refined_day(duck_name_or_default(), code, day)
    except Exception as error:
        sys.exit(f"Quack, {explain(error)} Your raw notes are safe: add -r to see them.")


def show_journal(day, raw):
    _, code = whose()
    if code is None:
        sys.exit("Run duck init here first.")
    day = day or date.today()
    notes = raw_notes(code, day)
    if not notes:
        sys.exit(f"No notes for {day}.")
    print("\n".join(notes) if raw else refined_or_exit(code, day))
