import unittest
from unittest.mock import MagicMock, patch

from quackalog.duck import talk
from quackalog.duck.inbox import send_reply
from quackalog.journal.journal import recent_entries
from quackalog.network.commands import NOT_CONNECTED
from tests.fakes import CODE, offline_app, use_empty_home


class FailedReply(unittest.TestCase):
    def test_the_text_comes_back(self):
        app = offline_app()
        send_reply(app, {"from": "asha", "name": "Asha"}, "on my way")
        problem, _, text = app.drafts.get_nowait()
        self.assertEqual((problem, text), (NOT_CONNECTED, "on my way"))


class CancelledTalk(unittest.TestCase):
    @patch("quackalog.duck.talk.close")
    @patch("quackalog.duck.talk.stop_listening")
    def test_what_was_said_is_dropped(self, *_):
        app = offline_app()
        old_queue = app.heard
        talk.cancel_listen(app)
        old_queue.put("never mind")
        self.assertTrue(app.heard.empty())


class TalkOffline(unittest.TestCase):
    def setUp(self):
        use_empty_home(self)

    @patch("quackalog.brain.context.latest_commits", return_value=[])
    @patch("quackalog.brain.respond.whose", return_value=("me", CODE))
    @patch("quackalog.brain.respond.ask", return_value="Quack!")
    def test_a_thought_is_answered_and_saved(self, *_):
        app = offline_app()
        talk.reply_into(app, talk.draft_or_answer, "the login bug is in the cookie")
        self.assertEqual(app.replies.get_nowait(), "Quack!")
        self.assertEqual([entry["text"] for entry in recent_entries(CODE)], ["the login bug is in the cookie"])

    @patch("quackalog.duck.talk.think")
    @patch("quackalog.duck.talk.fill_entry")
    @patch("quackalog.duck.talk.draft_command", return_value="@ravi task Use websockets")
    def test_a_draft_can_be_kept_as_a_note(self, _, __, think):
        app = offline_app()
        app.dialogue = MagicMock()
        talk.reply_into(app, talk.draft_or_answer, "Ravi and I agreed on websockets")
        *_, on_cancel = app.drafts.get_nowait()
        on_cancel()
        think.assert_called_once_with(app, talk.answer_note, "Ravi and I agreed on websockets")


if __name__ == "__main__":
    unittest.main()
