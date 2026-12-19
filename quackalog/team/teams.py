from quackalog.network.wire import Refused, ask_once
from quackalog.team.ask import ask


# `ask_team` asks over the running duck's connection. Each member has an id, a name and a role.
def members(ask_team):
    return ask_team("members")


def member_names(ask_team):
    return {member["id"]: member["name"] for member in members(ask_team)}


# One word per person, as it is typed after an @.
def handle(name):
    return "".join(name.split())


def create_team(role, email):
    return ask_once("create_team", role=role, email=email)


def join_team(email):
    while True:
        code = (ask("Join code") or "").upper()
        try:
            return ask_once("join_team", code=code, email=email)
        except Refused as error:
            print(f"{error} Try again.")
