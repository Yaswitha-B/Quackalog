import uuid

from quackalog.team.ask import ask
from quackalog.store.keys import PROFILE, person_key
from quackalog.core.local_state import save_user_id, saved_user_id
from quackalog.store.db import add_to_set, put


def new_profile(user_id, name):
    name = ask("Your name", name)
    return {
        "pk": person_key(user_id),
        "sk": PROFILE,
        "name": name,
        "nickname": ask("Nickname", name),
        "duck_name": ask("Your duck's name", "Ducky"),
        "github": ask("GitHub username", name),
        "settings": {},
    }


def create_profile(name):
    user_id = uuid.uuid4().hex
    put(new_profile(user_id, name))
    save_user_id(user_id)
    return user_id


# One-time sign-in: the user id is made once and reused in every repo.
def sign_in(name, email):
    user_id = saved_user_id() or create_profile(name)
    add_to_set(person_key(user_id), PROFILE, "emails", email)
    return user_id
