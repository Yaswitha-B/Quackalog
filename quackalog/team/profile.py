from quackalog.core.local_state import save_token, save_user_id, saved_token
from quackalog.network.wire import ask_once


def sign_up(name, email, github):
    person = ask_once("sign_up", name=name, email=email, github=github)
    save_user_id(person["user_id"])
    save_token(person["token"])


# One-time sign-up: the same person is used in every repo, and each git email they use is added.
def sign_in(name, email, github):
    if saved_token():
        ask_once("add_email", email=email)
    else:
        sign_up(name, email, github)
