from datetime import date

from quackalog.brain.agent import complete
from quackalog.brain.journal_prompt import EXAMPLES, INSTRUCTIONS, request
from quackalog.core.settings import EARLIER_DAYS, EARLIER_DAY_LENGTH, JOURNAL_TOKENS
from quackalog.journal.files import journaled_days, read_text, refined_file, write_text
from quackalog.journal.journal import raw_notes


def refined_before(code, day):
    return read_text(refined_file(code, day))


# An earlier day is read as its refined entry if there is one, else as its raw notes.
def earlier_day(code, day):
    text = refined_before(code, day) or "\n".join(raw_notes(code, day))
    return f"{day:%A %Y-%m-%d}:\n{text[:EARLIER_DAY_LENGTH]}"


def earlier_days(code, day):
    days = [earlier for earlier in journaled_days(code) if earlier < day]
    return "\n\n".join(earlier_day(code, earlier) for earlier in days[-EARLIER_DAYS:])


def write_refined(duck_name, code, day):
    return complete(INSTRUCTIONS.format(duck=duck_name), request(earlier_days(code, day), raw_notes(code, day)),
                    EXAMPLES, max_tokens=JOURNAL_TOKENS, temperature=0)


# A past day can't change, so its entry is written once and kept. Today's is always fresh.
def refined_day(duck_name, code, day):
    if day >= date.today():
        return write_refined(duck_name, code, day)
    if not refined_before(code, day):
        write_text(refined_file(code, day), write_refined(duck_name, code, day))
    return refined_before(code, day)
