import msvcrt

from quack.hashing import sha
from quack.settings import LOCAL_DIR

LOCK_DIR = LOCAL_DIR / "locks"


def lock_path(repo_root):
    return LOCK_DIR / f"{sha(str(repo_root))[:12]}.lock"


# Windows file lock: the OS frees it when the process ends, even on a crash,
# so a stale lock file never blocks the next start.
def take_lock(repo_root):
    LOCK_DIR.mkdir(parents=True, exist_ok=True)
    handle = open(lock_path(repo_root), "w")
    try:
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        handle.close()
        return None
    return handle
