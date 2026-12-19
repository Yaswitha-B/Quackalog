import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from quackalog.core.command import NO_WINDOW
from quackalog.core.settings import LOCAL_DIR

LOG_FILE = LOCAL_DIR / "duck.log"


def in_thread(work, *details):
    threading.Thread(target=work, args=details, daemon=True).start()


# Results come back in the order of `items`.
def in_parallel(work, items):
    with ThreadPoolExecutor() as pool:
        return list(pool.map(work, items))


# pythonw runs without a console window on Windows; elsewhere plain python is fine.
def background_python():
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    return str(pythonw) if pythonw.exists() else sys.executable


# Runs without a window, so the terminal is free and closing it doesn't stop the duck.
# Output goes to ~/.quackalog/duck.log, since there is no terminal to show it.
def spawn(command, **options):
    LOCAL_DIR.mkdir(exist_ok=True)
    log = open(LOG_FILE, "a")
    return subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=log,
        creationflags=NO_WINDOW,
        start_new_session=True,
        **options,
    )


# UTF-8, so a name in any script can be logged.
def spawn_module(module, cwd):
    return spawn([background_python(), "-m", module], cwd=cwd, env={**os.environ, "PYTHONUTF8": "1"})


def last_log_line():
    return LOG_FILE.read_text(encoding="utf-8", errors="replace").strip().rpartition("\n")[2]
