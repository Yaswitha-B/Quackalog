import json

import people
from checks import TEXT_LENGTH, Refused, choice_in, list_in, number_in, text_in
from rows import (delete, id_after, index_rows, is_member, member_rows, message_key, nickname, now, person_key, person_rows,
                  put, team_key)

ROW_ONLY = {"pk", "sk", "expires"}
MAX_BATCH = 90_000  # API Gateway sends at most 128 KB at once
MAX_DECISIONS = 20
NEW_TEAM_ROLES = {"solo", "leader"}


def sign_up(body):
    return people.create_person(text_in(body, "name"), text_in(body, "github"), text_in(body, "email"))


def add_email(user_id, code, body):
    people.save_email(user_id, text_in(body, "email"))


def name_duck(user_id, code, body):
    people.save_duck_name(user_id, text_in(body, "duck_name"))


def create_team(user_id, code, body):
    role, email = choice_in(body, "role", NEW_TEAM_ROLES), text_in(body, "email")
    new_code = people.new_code()
    people.add_member(user_id, new_code, role, email)
    return new_code


# Joining again changes nothing, so a leader stays the leader.
def join_team(user_id, code, body):
    wanted, email = text_in(body, "code"), text_in(body, "email")
    if not people.team_exists(wanted):
        raise Refused("No team has that code.")
    if not is_member(user_id, wanted):
        people.add_member(user_id, wanted, "member", email)
    return wanted


def member(row):
    user_id = id_after(row["pk"])
    return {"id": user_id, "name": nickname(user_id), "role": row["role"]}


def members(user_id, code, body):
    return [member(row) for row in member_rows(code)]


def share_decision(user_id, code, body):
    text, time = text_in(body, "text", TEXT_LENGTH), now()
    put(user_id, f"DECISION#{code}#{time}", text=text, gsi_pk=team_key(code), gsi_sk=f"DECISION#{time}")


def decisions(user_id, code, body):
    limit = number_in(body, "limit", MAX_DECISIONS)
    newest = index_rows(team_key(code), "DECISION#", ScanIndexForward=False, Limit=limit)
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
    for time in list_in(body, "times"):
        delete(person_key(user_id), message_key(code, time))


PERSON_ASKS = {"add_email": add_email, "name_duck": name_duck, "create_team": create_team, "join_team": join_team}
TEAM_ASKS = {"members": members, "share_decision": share_decision, "decisions": decisions, "waiting": waiting,
             "collected": collected}


# What a duck may ask depends on its connection: signed in, and for which team.
def allowed_asks(user_id, code):
    return {**(PERSON_ASKS if user_id else {}), **(TEAM_ASKS if code else {})}


def answer(user_id, code, body):
    asks = allowed_asks(user_id, code)
    do = text_in(body, "do")
    if do not in asks:
        raise Refused("This duck can't ask for that.")
    return asks[do](user_id, code, body)


# The reply carries the question's id, so the duck can match the two.
def reply_to(body, work, *details):
    try:
        return {"id": body.get("id"), "answer": work(*details)}
    except Refused as error:
        return {"id": body.get("id"), "error": str(error)}
