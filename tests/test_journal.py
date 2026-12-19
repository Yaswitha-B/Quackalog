import unittest

from quackalog.journal.journal import matching_entries, save_note
from tests.fakes import CODE, use_empty_home


class Search(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)
        save_note(CODE, "picked Redis for the cache because it is fast")
        for number in range(8):
            save_note(CODE, f"worked on screen {number}")

    def found(self, text):
        return [entry["text"] for entry in matching_entries(CODE, text)]

    def test_an_old_note_is_found_by_its_words(self):
        self.assertEqual(self.found("why did we pick redis?"), ["picked Redis for the cache because it is fast"])

    def test_nothing_in_common_finds_nothing(self):
        self.assertEqual(self.found("what about the login page?"), [])


if __name__ == "__main__":
    unittest.main()
