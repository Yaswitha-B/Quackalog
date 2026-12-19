import unittest
from unittest.mock import patch

from quackalog.duck import main
from quackalog.duck.welcome import welcome_back
from quackalog.network.logs import TEAM_UPDATES, keep, unseen
from tests.fakes import CODE, offline_app, use_empty_home


def message(kind, text, minute):
    return {"from": "asha", "name": "Asha", "to": "team", "kind": kind, "text": text,
            "time": f"2026-12-19T10:{minute:02}:00.000000Z"}


class Welcome(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)
        self.app = offline_app()
        self.app.mailbox.collected.set()

    def test_it_says_what_the_team_did(self):
        keep(CODE, message("push", "I pushed 1 commit to main:\n- Add login\n\nFiles:\napp.py", 1))
        text, _ = welcome_back(self.app.mailbox)
        self.assertIn("What your team did:\n- Asha (@team): I pushed 1 commit to main: - Add login", text)
        self.assertNotIn("app.py", text)

    @patch("quackalog.duck.main.say")
    def test_told_updates_are_seen_but_messages_still_come(self, _):
        keep(CODE, message("push", "I pushed to main.", 1))
        keep(CODE, message("broadcast", "standup at 6", 2))
        main.say_hello(self.app, *welcome_back(self.app.mailbox))
        self.assertEqual(unseen(CODE, TEAM_UPDATES), [])
        self.assertEqual(len(self.app.mailbox.unanswered()), 1)

    def test_nothing_new_is_a_plain_hello(self):
        self.assertEqual(welcome_back(self.app.mailbox), (None, []))


if __name__ == "__main__":
    unittest.main()
