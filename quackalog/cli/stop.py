import os
import signal

from quackalog.core.lock import is_locked, saved_pid
from quackalog.git.git_info import require_repo


def stop():
    root = require_repo()
    if not is_locked(root):
        print("No duck is running for this repo.")
        return
    os.kill(saved_pid(root), signal.SIGTERM)
    print("Duck stopped.")
