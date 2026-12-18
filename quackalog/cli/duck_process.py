import os
import sys

from quackalog.core.lock import save_pid, take_lock
from quackalog.duck.main import main as run_duck
from quackalog.git.git_info import require_repo


# The background process that `duck run` starts. It holds the lock while the duck runs.
def run_here():
    root = require_repo()
    lock = take_lock(root)
    if lock is None:
        sys.exit("The duck is already running for this repo.")
    save_pid(root, os.getpid())
    with lock:
        run_duck()


if __name__ == "__main__":
    run_here()
