from quackalog.team.ask import ask
from quackalog.store.keys import MEMBER, PROFILE, id_after, member_key, person_key, repo_key
from quackalog.store.db import get, put, team_rows


def membership(user_id, code, role, email):
    return {
        "pk": person_key(user_id),
        "sk": repo_key(code),
        "role": role,
        "email": email,
        "gsi_pk": repo_key(code),
        "gsi_sk": member_key(user_id),
    }


def members(code):
    return team_rows(repo_key(code), MEMBER)


def member_names(code):
    return {id_after(row["pk"]): get(row["pk"], PROFILE)["nickname"] for row in members(code)}


# One word per person, as it is typed after an @.
def handle(name):
    return "".join(name.split())


def ask_join_code():
    while True:
        code = (ask("Join code") or "").upper()
        if members(code):
            return code
        print("No team has that code. Try again.")


def add_member(user_id, code, role, email):
    put(membership(user_id, code, role, email))
    return code
