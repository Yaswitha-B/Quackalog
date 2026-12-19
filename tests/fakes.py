"""Stand-ins for tests: a home folder that is thrown away, and a duck with no window."""
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from quackalog.duck.app import App
from quackalog.network.mailbox import Mailbox

CODE = "TESTCODE"


# Every file the duck keeps goes to a temporary folder while the test runs.
def use_empty_home(test):
    folder = tempfile.TemporaryDirectory()
    test.addCleanup(folder.cleanup)
    for module in ("core.local_state", "core.background", "journal.files", "team.solo"):
        patcher = patch(f"quackalog.{module}.LOCAL_DIR", Path(folder.name))
        patcher.start()
        test.addCleanup(patcher.stop)
    locks = patch("quackalog.core.lock.LOCK_DIR", Path(folder.name) / "locks")
    locks.start()
    test.addCleanup(locks.stop)


def offline_app():
    return App(root=None, label=None, photos={}, duck=SimpleNamespace(x=0, y=0), dialogue=None,
               mailbox=Mailbox("me", CODE, "token"), repo=None)
