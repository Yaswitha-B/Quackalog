import unittest
from unittest.mock import patch

from quackalog.duck import talk
from quackalog.journal.journal import recent_entries
from tests.fakes import CODE, offline_app, use_empty_home


class TalkOffline(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)

    @patch("quackalog.brain.context.latest_commits", return_value=[])
    @patch("quackalog.brain.respond.whose", return_value=("me", CODE))
    @patch("quackalog.brain.respond.ask", return_value="Quack!")
    def test_a_thought_is_answered_and_saved(self, *_):
        app = offline_app()
        talk.reply_into(app, "the login bug is in the cookie")
        self.assertEqual(app.replies.get_nowait(), "Quack!")
        self.assertEqual([entry["text"] for entry in recent_entries(CODE)], ["the login bug is in the cookie"])


if __name__ == "__main__":
    unittest.main()
