import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from quackalog.core import lock
from quackalog.core.local_state import save_muted
from quackalog.duck import controls, sound, talk
from tests.fakes import offline_app, use_empty_home


class Nap(unittest.TestCase):
    def test_a_napping_duck_can_be_called_back(self):
        app = offline_app()
        app.root = MagicMock()
        app.dialogue = SimpleNamespace(card=MagicMock())
        controls.nap(app)
        controls.wake(app)
        app.root.after_cancel.assert_called_once()
        app.root.deiconify.assert_called_once()

    def test_a_call_is_heard_once(self):
        use_empty_home(self)
        lock.LOCK_DIR.mkdir(parents=True)
        lock.call_duck("repo")
        self.assertEqual([lock.was_called("repo"), lock.was_called("repo")], [True, False])


class Mute(unittest.TestCase):
    def test_a_muted_duck_is_silent(self):
        use_empty_home(self)
        with patch("quackalog.duck.sound.winsound.PlaySound") as play:
            save_muted(True)
            sound.quack()
            play.assert_not_called()
            save_muted(False)
            sound.quack()
            play.assert_called_once()


class Sending(unittest.TestCase):
    @patch("quackalog.duck.talk.run_command", return_value=None)
    def test_a_sent_message_is_confirmed(self, _):
        app = offline_app()
        talk.send_command(app, "@ravi lunch?")
        self.assertEqual(app.notices.get_nowait(), "Sent: @ravi lunch?")

    def test_an_empty_team_is_not_told_sent(self):
        app = offline_app()
        app.names = ["team", "me"]
        talk.send_command(app, "@team task Pull main")
        self.assertEqual(app.drafts.get_nowait()[0], talk.NO_TEAMMATES)


if __name__ == "__main__":
    unittest.main()
