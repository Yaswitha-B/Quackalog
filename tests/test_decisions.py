import unittest

from quackalog.core.local_state import read_list
from quackalog.journal.decisions import is_decision, queue_decision, share_decisions, unshared_file
from quackalog.network.wire import MAX_BYTES, packed, question
from tests.fakes import CODE, use_empty_home


def offline(do, **details):
    raise ConnectionError("offline")


class Decisions(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)
        self.told = []

    def test_only_clear_decisions_are_shared(self):
        self.assertTrue(is_decision("Decided to use Redis"))
        self.assertFalse(is_decision("we will see if this works"))

    def test_one_made_offline_is_shared_later_and_once(self):
        shared = []
        queue_decision(CODE, "decided to use Redis")
        share_decisions(offline, self.told.append, CODE)
        self.assertEqual(read_list(unshared_file(CODE)), ["decided to use Redis"])
        for _ in range(2):
            share_decisions(lambda do, text: shared.append(text), self.told.append, CODE)
        self.assertEqual(shared, ["decided to use Redis"])
        self.assertEqual(self.told, [])

    def test_one_too_long_does_not_hold_up_the_rest(self):
        shared = []

        def ask_team(do, **details):
            packed(question(do, details))
            shared.append(details["text"])

        queue_decision(CODE, "decided " + "x" * MAX_BYTES)
        queue_decision(CODE, "decided to use Redis")
        share_decisions(ask_team, self.told.append, CODE)
        self.assertEqual(shared, ["decided to use Redis"])
        self.assertEqual(read_list(unshared_file(CODE)), [])
        self.assertEqual(len(self.told), 1)
        self.assertIn("too long", self.told[0])


if __name__ == "__main__":
    unittest.main()
