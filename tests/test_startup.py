import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from quackalog.core.startup import shortcut, start_with_windows, startup_folder, stop_starting_with_windows


@unittest.skipUnless(os.name == "nt", "Windows only")
class Startup(unittest.TestCase):
    def test_the_shortcut_comes_and_goes(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"APPDATA": folder}):
            startup_folder().mkdir(parents=True)
            repo = Path(folder) / "it's a repo"
            self.assertTrue(start_with_windows(repo))
            stop_starting_with_windows(repo)
            self.assertFalse(shortcut(repo).exists())


if __name__ == "__main__":
    unittest.main()
