import sys

from quackalog.network.logs import LOG_NAMES, log_entries, mark_log_seen, unseen
from quackalog.team.sentences import log_line
from quackalog.team.whose import code_or_exit


def marked_line(entry, is_new):
    return f"{'new' if is_new else '   '}   " + log_line(entry).replace("\n", "\n      ")


def show_log(name):
    if name not in LOG_NAMES:
        sys.exit(f"Pick a log: {', '.join(LOG_NAMES)}.")
    code = code_or_exit()
    entries, new = log_entries(code, name), unseen(code, name)
    for entry in entries:
        print(marked_line(entry, entry in new))
    if not entries:
        print(f"No {name} yet.")
    mark_log_seen(code, name, entries)
