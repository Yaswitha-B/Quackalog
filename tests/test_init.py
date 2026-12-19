import unittest
from pathlib import Path
from unittest.mock import patch

from quackalog.core.local_state import saved_repo_code
from quackalog.duck.solo_mailbox import ALONE, SoloMailbox
from quackalog.journal.journal import recent_entries, save_note
from quackalog.network.commands import run_command
from quackalog.team import init_flow
from quackalog.team.ask import choose
from quackalog.team.solo import is_solo
from quackalog.team.todos import unfinished_todos
from tests.fakes import CODE, use_empty_home

ROOT = Path("repo")


def typing(*answers):
    return patch("builtins.input", side_effect=answers)


class Init(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)

    @patch("quackalog.team.init_flow.ask_network", side_effect=AssertionError("asked for a network"))
    def test_working_alone_needs_no_network(self, _):
        with typing("Quackers", "alone"):
            init_flow.set_up(ROOT)
        self.assertTrue(is_solo(saved_repo_code(ROOT)))

    @patch.multiple(init_flow, ensure_network=lambda: None, load_git_config=lambda root: None,
                    who_am_i=lambda config: ("Asha", "a@example.com"), github_owner=lambda config: None,
                    sign_in=lambda *who: None, share_duck_name=lambda name: None, get_code=lambda email: CODE)
    def test_notes_made_alone_come_to_the_team(self):
        with typing("Quackers", "alone"):
            init_flow.set_up(ROOT)
        save_note(saved_repo_code(ROOT), "an early idea")
        with typing("team"):
            init_flow.set_up(ROOT)
        self.assertEqual(recent_entries(CODE)[0]["text"], "an early idea")

    def test_a_short_answer_is_enough(self):
        with typing("", "x", "T"):
            self.assertEqual(choose("Alone or team?", ["alone", "team"]), "team")


class Alone(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)
        self.mailbox = SoloMailbox(None, "solo-1", None)

    def test_a_to_do_for_myself_works(self):
        self.assertIsNone(run_command(self.mailbox, "@me task Write the docs"))
        self.assertEqual([todo["title"] for todo in unfinished_todos("solo-1")], ["Write the docs"])

    def test_a_message_says_why_it_was_not_sent(self):
        self.assertEqual(run_command(self.mailbox, "@team hello"), ALONE)


if __name__ == "__main__":
    unittest.main()
