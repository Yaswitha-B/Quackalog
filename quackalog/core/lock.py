import sys

from quackalog.core.hashing import sha
from quackalog.core.settings import LOCAL_DIR

LOCK_DIR = LOCAL_DIR / "locks"


def repo_file(repo_root, extension):
    return LOCK_DIR / f"{sha(str(repo_root))[:12]}.{extension}"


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
    handle = open(repo_file(repo_root, "lock"), "w")
    try:
        lock_file(handle)
    except OSError:
        handle.close()
        return None
    return handle


def is_locked(repo_root):
    handle = take_lock(repo_root)
    if handle is None:
        return True
    handle.close()
    return False


# Saved once the duck's window is up, so duck run knows it really started.
def save_pid(repo_root, pid):
    repo_file(repo_root, "pid").write_text(str(pid))


def has_pid(repo_root):
    return repo_file(repo_root, "pid").exists()


def forget_pid(repo_root):
    repo_file(repo_root, "pid").unlink(missing_ok=True)


# How `duck run` calls back a duck that is napping: it leaves a file, and the duck takes it away.
def call_duck(repo_root):
    repo_file(repo_root, "call").touch()


def was_called(repo_root):
    note = repo_file(repo_root, "call")
    called = note.exists()
    note.unlink(missing_ok=True)
    return called


def saved_pid(repo_root):
    return int(repo_file(repo_root, "pid").read_text())
