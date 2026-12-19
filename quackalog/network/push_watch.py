import sys
import time
import zlib

from quackalog.core.local_state import save_push_time, saved_push_time
from quackalog.git.pushes import describe_push, origin_moves, pushed_files, pushed_titles, pushes_after
from quackalog.network.actions import broadcast
from quackalog.network.push_files import with_files
from quackalog.network.wire import NETWORK_ERRORS

CHECK_SECONDS = 5
READ_ERRORS = (OSError, ValueError, IndexError, zlib.error)


# The time is saved only after sending, so a push made offline is told later.
def tell_pushes(mailbox, repo_root):
    moves = origin_moves(repo_root)
    for push in pushes_after(moves, saved_push_time(repo_root)):
        text = describe_push(push.branch, pushed_titles(repo_root, push, moves))
        mailbox.send(broadcast(with_files(text, pushed_files(repo_root, push, moves)), "push"))
        save_push_time(repo_root, push.time)


# Runs on its own thread. The first time in a repo, older pushes are not news.
def watch_pushes(mailbox, repo_root):
    if saved_push_time(repo_root) is None:
        save_push_time(repo_root, int(time.time()))
    while True:
        mailbox.link.connected.wait()
        try:
            tell_pushes(mailbox, repo_root)
        except (*NETWORK_ERRORS, *READ_ERRORS) as error:
            print(f"Push not told yet: {error!r}", file=sys.stderr)
        time.sleep(CHECK_SECONDS)
