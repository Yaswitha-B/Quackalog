import sys
import time
import zlib

from quackalog.core.local_state import save_push_time, saved_push_time
from quackalog.git.pushes import describe_push, origin_moves, pushed_titles, pushes_after
from quackalog.network.actions import broadcast
from quackalog.network.commands import SEND_ERRORS

CHECK_SECONDS = 5
READ_ERRORS = (OSError, ValueError, IndexError, zlib.error)


# The time is saved only after sending, so a push made offline is told later.
def tell_pushes(mailbox, repo_root):
    moves = origin_moves(repo_root)
    for push in pushes_after(moves, saved_push_time(repo_root)):
        mailbox.send(broadcast(describe_push(push.branch, pushed_titles(repo_root, push, moves))))
        save_push_time(repo_root, push.time)


# Runs on its own thread. The first time in a repo, older pushes are not news.
def watch_pushes(mailbox, repo_root):
    if saved_push_time(repo_root) is None:
        save_push_time(repo_root, int(time.time()))
    while True:
        mailbox.link.connected.wait()
        try:
            tell_pushes(mailbox, repo_root)
        except (*SEND_ERRORS, *READ_ERRORS) as error:
            print(f"Push not told yet: {error!r}", file=sys.stderr)
        time.sleep(CHECK_SECONDS)
