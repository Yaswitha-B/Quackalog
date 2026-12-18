import sys

from quackalog.core.local_state import saved_repo_code
from quackalog.core.lock import take_lock
from quackalog.duck.main import main as run_duck
from quackalog.git.git_info import require_repo


def run():
    root = require_repo()
    if not saved_repo_code(root):
        sys.exit("Run duck init here first.")
    lock = take_lock(root)
    if lock is None:
        sys.exit("The duck is already running for this repo.")
    # Keep `lock` referenced: once it is garbage-collected, the file closes and the lock is gone.
    with lock:
        run_duck()
