import tkinter as tk
import unittest

from quackalog.duck.todo_panel import TodoPanel
from quackalog.team.todos import add_todo, all_todos, clear_finished, listed_todos, new_todo, set_todo_status
from tests.fakes import CODE, use_empty_home


def titles(todos):
    return [todo["title"] for todo in todos]


class Todos(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)

    def test_cleared_ones_leave_the_list_but_not_the_file(self):
        for title in ("write docs", "fix login"):
            add_todo(CODE, new_todo(title))
        set_todo_status(CODE, all_todos(CODE)[0]["id"], "done")
        clear_finished(CODE)
        self.assertEqual(titles(listed_todos(CODE)), ["fix login"])
        self.assertEqual(titles(all_todos(CODE)), ["write docs", "fix login"])

    def test_one_typed_in_the_panel_is_added(self):
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        panel = TodoPanel(root, lambda: listed_todos(CODE), None, lambda title: add_todo(CODE, new_todo(title)), None)
        panel.window.withdraw()
        panel.entry.insert(0, "  book tickets ")
        panel.add()
        self.assertEqual(titles(panel.shown), ["book tickets"])
        self.assertEqual(panel.entry.get(), "")


if __name__ == "__main__":
    unittest.main()
