import sys

from quackalog.core.hashing import sha
from quackalog.core.settings import LOCAL_DIR

LOCK_DIR = LOCAL_DIR / "locks"


def lock_path(repo_root):
    return LOCK_DIR / f"{sha(str(repo_root))[:12]}.lock"


def lock_file(handle):
    if sys.platform == "win32":
        import msvcrt
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)


# An OS file lock: freed when the process ends, even on a crash,
# so a stale lock file never blocks the next run. Works on Windows and Linux.
def take_lock(repo_root):
    LOCK_DIR.mkdir(parents=True, exist_ok=True)
    handle = open(lock_path(repo_root), "w")
    try:
        lock_file(handle)
    except OSError:
        handle.close()
        return None
    return handle
