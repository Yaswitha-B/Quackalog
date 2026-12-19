import json

import people
from rows import (delete, id_after, index_rows, is_member, member_rows, message_key, nickname, now, person_key, person_rows,
                  put, team_key)

ROW_ONLY = {"pk", "sk", "expires"}
MAX_BATCH = 90_000  # API Gateway sends at most 128 KB at once
MAX_DECISIONS = 20
NEW_TEAM_ROLES = {"solo", "leader"}


class Refused(Exception):
    pass


def sign_up(body):
    return people.create_person(body["name"], body["github"], body["email"])


def add_email(user_id, code, body):
    people.save_email(user_id, body["email"])


def name_duck(user_id, code, body):
    people.save_duck_name(user_id, body["duck_name"])


def create_team(user_id, code, body):
    if body["role"] not in NEW_TEAM_ROLES:
        raise Refused("A new team is either solo or has a leader.")
    new_code = people.new_code()
    people.add_member(user_id, new_code, body["role"], body["email"])
    return new_code


# Joining again changes nothing, so a leader stays the leader.
def join_team(user_id, code, body):
    if not people.team_exists(body["code"]):
        raise Refused("No team has that code.")
    if not is_member(user_id, body["code"]):
        people.add_member(user_id, body["code"], "member", body["email"])
    return body["code"]


def member(row):
    user_id = id_after(row["pk"])
    return {"id": user_id, "name": nickname(user_id), "role": row["role"]}


def members(user_id, code, body):
    return [member(row) for row in member_rows(code)]


def share_decision(user_id, code, body):
    time = now()
    put(user_id, f"DECISION#{code}#{time}", text=body["text"], gsi_pk=team_key(code), gsi_sk=f"DECISION#{time}")


def decisions(user_id, code, body):
    newest = index_rows(team_key(code), "DECISION#", ScanIndexForward=False, Limit=min(body["limit"], MAX_DECISIONS))
    return [{"id": id_after(row["pk"]), "text": row["text"]} for row in newest]


def as_message(row):
    return {field: value for field, value in row.items() if field not in ROW_ONLY}


# As many as fit in one reply. The duck asks again until there are none left.
def waiting(user_id, code, body):
    batch, size = [], 0
    for message in map(as_message, person_rows(user_id, message_key(code))):
        size += len(json.dumps(message))
        if size > MAX_BATCH:
            break
        batch.append(message)
    return batch


# Sent once the duck has saved them, so nothing is deleted before it is safe.
def collected(user_id, code, body):
    for time in body["times"]:
        delete(person_key(user_id), message_key(code, time))


PERSON_ASKS = {"add_email": add_email, "name_duck": name_duck, "create_team": create_team, "join_team": join_team}
TEAM_ASKS = {"members": members, "share_decision": share_decision, "decisions": decisions, "waiting": waiting,
             "collected": collected}


# What a duck may ask depends on its connection: signed in, and for which team.
def allowed_asks(user_id, code):
    return {**(PERSON_ASKS if user_id else {}), **(TEAM_ASKS if code else {})}


def answer(user_id, code, body):
    asks = allowed_asks(user_id, code)
    if body["do"] not in asks:
        raise Refused("This duck can't ask for that.")
    return asks[body["do"]](user_id, code, body)


# The reply carries the question's id, so the duck can match the two.
def reply_to(body, work, *details):
    try:
        return {"id": body["id"], "answer": work(*details)}
    except Refused as error:
        return {"id": body["id"], "error": str(error)}
