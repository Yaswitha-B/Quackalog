import os
import shutil
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from quackalog.core.background import spawn
from quackalog.core.settings import OLLAMA_HOST

WINDOWS_OLLAMA = Path.home() / "AppData/Local/Programs/Ollama/ollama.exe"
# The very first start is slow: Windows scans the new program.
START_SECONDS = 60


def is_up():
    try:
        with urlopen(f"{OLLAMA_HOST}/api/version", timeout=2):
            return True
    except (URLError, TimeoutError):
        return False


def ollama_program():
    return shutil.which("ollama") or str(WINDOWS_OLLAMA)


def wait_until_up():
    deadline = time.monotonic() + START_SECONDS
    while not is_up():
        if time.monotonic() > deadline:
            raise ConnectionError("Ollama did not start")
        time.sleep(0.5)


def ensure_server():
    if not is_up():
        spawn([ollama_program(), "serve"], env={**os.environ, "OLLAMA_HOST": OLLAMA_HOST})
        wait_until_up()
