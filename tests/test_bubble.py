import unittest

from quackalog.duck.card import layout_card
from quackalog.duck.config import DUCK_SIZE
from quackalog.duck.dialogue import make_dialogue, show_message
from quackalog.duck.window import make_window, work_area


class Bubble(unittest.TestCase):
    def setUp(self):
        self.root = make_window()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.dialogue = make_dialogue(self.root, lambda: None)

    # Reads the place asked for, because a hidden window is not moved.
    def asked_place(self, duck_y):
        asked = []
        self.dialogue.card.window.geometry = asked.append
        layout_card(self.dialogue.card, 300, duck_y)
        size, _, top = asked[0].split("+")
        return int(top), int(top) + int(size.split("x")[1])

    def test_a_long_message_stays_on_screen(self):
        area = work_area(0, 0)
        show_message(self.dialogue, "\n".join(["a line of a stack trace"] * 100), lambda: None)
        for duck_y in (area.top, area.bottom // 2, area.bottom - DUCK_SIZE):
            top, bottom = self.asked_place(duck_y)
            self.assertGreaterEqual(top, area.top)
            self.assertLessEqual(bottom, area.bottom)

    def test_a_short_message_takes_one_row(self):
        show_message(self.dialogue, "Quack!", lambda: None)
        self.assertEqual(self.dialogue.message.cget("height"), 1)


if __name__ == "__main__":
    unittest.main()
