import json
from functools import cache

import boto3

from checks import TEXT_LENGTH, choice_in, text_in
from rows import delete, id_after, is_member, member_rows, message_key, nickname, now, person_rows, put

CHAT_KINDS = {"chat", "broadcast", "alert", "push"}
STATUSES = {"open", "in progress", "done", "stuck", "rejected"}


def response(status):
    return {"statusCode": status}


@cache
def management(endpoint):
    return boto3.client("apigatewaymanagementapi", endpoint_url=endpoint)


def send(client, connection_id, data):
    client.post_to_connection(ConnectionId=connection_id, Data=json.dumps(data).encode())


def push_one(client, row, message):
    try:
        send(client, id_after(row["sk"]), message)
        return True
    except client.exceptions.GoneException:
        delete(row["pk"], row["sk"])
        return False


# True if at least one of the person's ducks got it.
def push(client, user_id, message):
    connections = [row for row in person_rows(user_id, "CONN#") if row["code"] == message["code"]]
    return any([push_one(client, row, message) for row in connections])


def message(user_id, code, kind, text, **extra):
    return {"from": user_id, "name": nickname(user_id), "code": code, "kind": kind, "text": text, "time": now(), **extra}


# Straight to the duck if it is online. If not, it is kept until that duck collects it.
def deliver(client, to, msg):
    if not push(client, to, msg):
        put(to, message_key(msg["code"], msg["time"]), **msg)


def deliver_to_member(client, to, msg):
    if not is_member(to, msg["code"]):
        return response(400)
    deliver(client, to, msg)
    return response(200)


def give_task(client, user_id, code, body):
    msg = message(user_id, code, "task", text_in(body, "title", TEXT_LENGTH), task_id=text_in(body, "task_id"))
    return deliver_to_member(client, text_in(body, "to"), msg)


def tell_status(client, user_id, code, body):
    msg = message(user_id, code, "status", choice_in(body, "status", STATUSES), task_id=text_in(body, "task_id"),
                  title=text_in(body, "title", TEXT_LENGTH))
    return deliver_to_member(client, text_in(body, "to"), msg)


def broadcast(client, msg):
    for row in member_rows(msg["code"]):
        member = id_after(row["gsi_sk"])
        if member != msg["from"]:
            deliver(client, member, msg)
    return response(200)


def chat(client, user_id, code, body):
    to = text_in(body, "to")
    msg = message(user_id, code, choice_in(body, "kind", CHAT_KINDS), text_in(body, "text", TEXT_LENGTH), to=to)
    return broadcast(client, msg) if to == "team" else deliver_to_member(client, to, msg)
