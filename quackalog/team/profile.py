import uuid

from quackalog.core.local_state import save_user_id, saved_user_id
from quackalog.store.db import add_to_set, put
from quackalog.store.keys import PROFILE, person_key


def new_profile(user_id, name, github):
    return {
        "pk": person_key(user_id),
        "sk": PROFILE,
        "name": name,
        "nickname": name,
        "github": github,
        "settings": {},
    }


def create_profile(name, github):
    user_id = uuid.uuid4().hex
    put(new_profile(user_id, name, github))
    save_user_id(user_id)
    return user_id


# One-time sign-in: the user id is made once and reused in every repo.
def sign_in(name, email, github):
    user_id = saved_user_id() or create_profile(name, github)
    add_to_set(person_key(user_id), PROFILE, "emails", email)
    return user_id
