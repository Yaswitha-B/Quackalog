import subprocess
import sys

from quack.git_info import require_repo
from quack.local_state import saved_repo_code
from quack.lock import take_lock
from quack.settings import DUCK_MAIN


def run_start():
    root = require_repo()
    if not saved_repo_code(root):
        sys.exit("Run duck init here first.")
    lock = take_lock(root)
    if lock is None:
        sys.exit("The duck is already running for this repo.")
    subprocess.run([sys.executable, str(DUCK_MAIN)], cwd=DUCK_MAIN.parent)
