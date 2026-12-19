import sys
import time

from quackalog.core.background import LOG_FILE, last_log_line, spawn_module
from quackalog.core.lock import call_duck, forget_pid, has_pid, is_locked
from quackalog.git.git_info import require_repo
from quackalog.team.whose import code_or_exit


# Ends when the duck's window is up, or when its process has stopped.
def wait_until_out(process, root):
    while process.poll() is None and not has_pid(root):
        time.sleep(0.2)


def run():
    root = require_repo()
    code_or_exit()
    if is_locked(root):
        call_duck(root)
        print("Your duck is already out, so I called it.")
        return
    forget_pid(root)
    wait_until_out(spawn_module("quackalog.cli.duck_process", root), root)
    if not has_pid(root):
        sys.exit(f"The duck couldn't start: {last_log_line()}\nMore in {LOG_FILE}")
    print("Your duck is out. Stop it with: duck stop")
