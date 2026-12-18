import subprocess
import sys
from pathlib import Path

from quackalog.core.settings import LOCAL_DIR

LOG_FILE = LOCAL_DIR / "duck.log"


# pythonw runs without a console window on Windows; elsewhere plain python is fine.
def background_python():
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    return str(pythonw) if pythonw.exists() else sys.executable


# Detached, so the terminal is free and closing it doesn't stop the duck.
# Output goes to ~/.quackalog/duck.log, since there is no terminal to show it.
def spawn(module, cwd):
    LOCAL_DIR.mkdir(exist_ok=True)
    log = open(LOG_FILE, "a")
    subprocess.Popen(
        [background_python(), "-m", module],
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=log,
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
        start_new_session=True,
    )
