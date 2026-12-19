import sys

from quackalog.core.background import spawn_module
from quackalog.core.lock import is_locked
from quackalog.git.git_info import require_repo
from quackalog.team.whose import code_or_exit


def run():
    root = require_repo()
    code_or_exit()
    if is_locked(root):
        sys.exit("The duck is already running for this repo.")
    spawn_module("quackalog.cli.duck_process", root)
    print("Your duck is out. Stop it with: duck stop")
