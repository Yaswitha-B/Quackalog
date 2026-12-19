import json
import queue
import threading
import time

from websockets.exceptions import WebSocketException

from quackalog.core.background import in_thread
from quackalog.network.wire import REPLY_SECONDS, answer_in, open_socket, packed, question

RETRY_SECONDS = 5


# One duck's live connection. It runs on its own thread and reconnects when the
# socket drops (API Gateway closes every connection after 2 hours). `on_message`
# runs on that thread, so it must never ask(): the answer arrives on the same thread.
class Link:
    def __init__(self, user_id, token, code, on_message, on_connect=lambda: None):
        self.who = (user_id, token, code)
        self.on_message = on_message
        self.on_connect = on_connect
        self.socket = None
        self.replies = {}
        self.connected = threading.Event()

    def start(self):
        in_thread(self.run)

    def run(self):
        while True:
            try:
                self.listen()
            except (OSError, WebSocketException) as error:
                print(f"Network: {error}")
            time.sleep(RETRY_SECONDS)

    def listen(self):
        with open_socket(*self.who) as self.socket:
            self.connected.set()
            in_thread(self.on_connect)
            try:
                for raw in self.socket:
                    self.receive(json.loads(raw))
            finally:
                self.connected.clear()

    # A duck message has a "kind" and an answer has an "id"; API Gateway's own errors have neither.
    def receive(self, message):
        if "kind" in message:
            self.on_message(message)
        elif message.get("id") in self.replies:
            self.replies[message["id"]].put(message)
        else:
            print(f"Network: {message}")

    def send(self, action):
        if not self.connected.is_set():
            raise ConnectionError("The duck is not connected to its team.")
        self.socket.send(packed(action))

    # Waits a moment for the connection, because the duck asks for names as it starts.
    def ask(self, do, **details):
        self.connected.wait(REPLY_SECONDS)
        asked = question(do, details)
        reply = self.replies[asked["id"]] = queue.Queue()
        try:
            self.send(asked)
            return answer_in(reply.get(timeout=REPLY_SECONDS))
        except queue.Empty:
            raise TimeoutError("The team's network did not answer.")
        finally:
            del self.replies[asked["id"]]
