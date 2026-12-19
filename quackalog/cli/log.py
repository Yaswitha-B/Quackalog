import sys
from datetime import datetime

from quackalog.duck.mail import sentence
from quackalog.network.logs import LOG_NAMES, log_entries, mark_log_seen, unseen
from quackalog.network.push_files import without_files
from quackalog.team.whose import code_or_exit

TIME_FORMAT = "%d %b %H:%M"


def local_time(time):
    return datetime.fromisoformat(time).astimezone().strftime(TIME_FORMAT)


def log_line(entry, is_new):
    text = sentence(without_files(entry)).replace("\n", "\n      ")
    return f"{'new' if is_new else '   '}   {local_time(entry['time'])}   {text}"


def show_log(name):
    if name not in LOG_NAMES:
        sys.exit(f"Pick a log: {', '.join(LOG_NAMES)}.")
    code = code_or_exit()
    entries, new = log_entries(code, name), unseen(code, name)
    for entry in entries:
        print(log_line(entry, entry in new))
    if not entries:
        print(f"No {name} yet.")
    mark_log_seen(code, name, entries)
