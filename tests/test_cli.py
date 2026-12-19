import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from quackalog.cli import commits, stop
from quackalog.git.git_info import require_repo


def printed(work):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        work()
    return output.getvalue()


class Cli(unittest.TestCase):
    @patch.multiple(commits, require_repo=lambda: None, load_git_config=lambda root: None,
                    origin_path=lambda config: "a/b", recent_commits=lambda path: [])
    def test_no_commits_says_so(self):
        self.assertIn("No commits", printed(commits.show_commits))

    @patch.multiple(stop, require_repo=lambda: None, is_locked=lambda root: True, has_pid=lambda root: False)
    def test_stopping_a_starting_duck_says_so(self):
        self.assertIn("still starting", printed(stop.stop))

    @unittest.skipUnless(os.name == "nt", "only Windows ignores case in paths")
    def test_a_repo_is_the_same_in_any_case(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / ".git").mkdir()
            with contextlib.chdir(folder):
                usual = require_repo()
            with contextlib.chdir(folder.upper()):
                self.assertEqual(str(require_repo()), str(usual))


if __name__ == "__main__":
    unittest.main()
