import sys

from quackalog.core.background import spawn_module
from quackalog.core.local_state import saved_repo_code
from quackalog.core.lock import is_locked
from quackalog.git.git_info import require_repo


def run():
    root = require_repo()
    if not saved_repo_code(root):
        sys.exit("Run duck init here first.")
    if is_locked(root):
        sys.exit("The duck is already running for this repo.")
    spawn_module("quackalog.cli.duck_process", root)
    print("Your duck is out. Stop it with: duck stop")
