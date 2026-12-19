import json
import secrets
from urllib.parse import urlencode

from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

from quackalog.core.local_state import saved_token, saved_user_id
from quackalog.core.settings import network_url

REPLY_SECONDS = 10
SAFE_STARTS = ("wss://", "ws://127.0.0.1")  # encrypted, or a test on this laptop


# The Lambda understood the question and said no. The text is for the person to read.
class Refused(Exception):
    pass


NETWORK_ERRORS = (OSError, WebSocketException, Refused)


def safe_url():
    if not network_url().startswith(SAFE_STARTS):
        raise ConnectionError("The network address must start with wss://")
    return network_url()


# The token goes in a header, because addresses end up in logs.
def open_socket(user_id=None, token=None, code=None):
    who = urlencode({name: value for name, value in {"user": user_id, "code": code}.items() if value})
    return connect(f"{safe_url()}?{who}", additional_headers={"Authorization": f"Bearer {token}"})


def question(do, details):
    return {"action": "ask", "id": secrets.token_hex(4), "do": do, **details}


# API Gateway's own errors have a "message" and no answer.
def answer_in(reply):
    if "answer" not in reply:
        raise Refused(reply.get("error") or reply.get("message"))
    return reply["answer"]


# For commands that run without the duck: one connection for one question. Before sign-up there is no user to name.
def ask_once(do, **details):
    user_id = saved_user_id() if saved_token() else None
    with open_socket(user_id, saved_token()) as socket:
        socket.send(json.dumps(question(do, details)))
        reply = json.loads(socket.recv(timeout=REPLY_SECONDS))
    return answer_in(reply)
