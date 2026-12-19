import os
import sys

from quackalog.brain.respond import get_ready
from quackalog.brain.week import finish_last_week
from quackalog.core.background import in_thread
from quackalog.core.lock import save_pid, take_lock
from quackalog.duck.main import main as run_duck
from quackalog.git.git_info import require_repo


# One after the other, since both use the model.
def start_brain():
    get_ready()
    finish_last_week()


# The background process that `duck run` starts. It holds the lock while the duck runs.
def run_here():
    root = require_repo()
    lock = take_lock(root)
    if lock is None:
        sys.exit("The duck is already running for this repo.")
    in_thread(start_brain)
    with lock:
        run_duck(on_ready=lambda: save_pid(root, os.getpid()))


if __name__ == "__main__":
    run_here()
