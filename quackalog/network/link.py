import json
import threading
import time
from urllib.parse import urlencode

from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

from quackalog.core.background import in_thread
from quackalog.core.settings import NETWORK_URL

RETRY_SECONDS = 5


def connect_url(user_id, code):
    return f"{NETWORK_URL}?{urlencode({'user': user_id, 'code': code})}"


# One duck's live connection. It runs on its own thread and reconnects when
# the socket drops (API Gateway closes every connection after 2 hours).
# Both callbacks run on that thread, so a UI must hand over to its own.
class Link:
    def __init__(self, user_id, code, on_message, on_connect=lambda: None):
        self.url = connect_url(user_id, code)
        self.on_message = on_message
        self.on_connect = on_connect
        self.socket = None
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
        with connect(self.url) as self.socket:
            self.connected.set()
            try:
                self.on_connect()
                for raw in self.socket:
                    self.receive(json.loads(raw))
            finally:
                self.connected.clear()

    # API Gateway's own error replies have no "kind"; only duck messages do.
    def receive(self, message):
        if "kind" in message:
            self.on_message(message)
        else:
            print(f"Network: {message}")

    def send(self, action):
        if not self.connected.is_set():
            raise ConnectionError("The duck is not connected to its team.")
        self.socket.send(json.dumps(action))
