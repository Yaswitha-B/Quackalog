import unittest
from types import SimpleNamespace
from unittest.mock import patch

from quackalog.brain.draft import draft_command

TEAM = ["Ravi", "Asha"]


def sorted_as(kind, to="ravi", text="Fix the login"):
    return patch("quackalog.brain.draft.sort_text", return_value=SimpleNamespace(kind=kind, to=to, text=text))


class Draft(unittest.TestCase):
    def test_any_wording_goes_to_the_model(self):
        with sorted_as("task") as sort:
            self.assertEqual(draft_command("Ravi should fix the login", TEAM), "@ravi task Fix the login")
        sort.assert_called_once_with("Ravi should fix the login", ["Ravi"])

    def test_the_model_is_not_asked_when_nobody_is_named(self):
        with sorted_as("task") as sort:
            self.assertIsNone(draft_command("the login is broken", TEAM))
        sort.assert_not_called()

    def test_a_note_or_no_answer_is_not_drafted(self):
        with sorted_as("note"):
            self.assertIsNone(draft_command("Ravi fixed the login", TEAM))
        with patch("quackalog.brain.draft.sort_text", return_value=None):
            self.assertIsNone(draft_command("Ravi fixed the login", TEAM))


if __name__ == "__main__":
    unittest.main()
