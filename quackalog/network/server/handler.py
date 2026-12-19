import json
import os
import time
from datetime import datetime, timezone
from functools import cache

import boto3
from boto3.dynamodb.conditions import Key

TEAM_INDEX = "team"
CONNECTION_SECONDS = 2 * 60 * 60
MAILBOX_SECONDS = 14 * 24 * 60 * 60
STATUSES = {"open", "in progress", "done", "stuck", "rejected"}

table = boto3.resource("dynamodb").Table(os.environ["TABLE"])


def expires_in(seconds):
    return int(time.time()) + seconds


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def response(status):
    return {"statusCode": status}


def id_after(key):
    return key.split("#", 1)[1]


def person_key(user_id):
    return f"PERSON#{user_id}"


def conn_key(connection_id):
    return f"CONN#{connection_id}"


def rows(condition, **options):
    return table.query(KeyConditionExpression=condition, **options)["Items"]


def person_rows(user_id, prefix):
    return rows(Key("pk").eq(person_key(user_id)) & Key("sk").begins_with(prefix))


def index_rows(gsi_pk, prefix):
    return rows(Key("gsi_pk").eq(gsi_pk) & Key("gsi_sk").begins_with(prefix), IndexName=TEAM_INDEX)


def get(pk, sk):
    return table.get_item(Key={"pk": pk, "sk": sk}).get("Item")


def delete(row):
    table.delete_item(Key={"pk": row["pk"], "sk": row["sk"]})


def is_member(user_id, code):
    return get(person_key(user_id), f"REPO#{code}") is not None


def members(code):
    return [id_after(row["gsi_sk"]) for row in index_rows(f"REPO#{code}", "MEMBER#")]


def connection_rows(connection_id):
    return index_rows(conn_key(connection_id), "PERSON#")


# The sender comes from the connection, never from the message body.
def sender(connection_id):
    row = connection_rows(connection_id)[0]
    return id_after(row["gsi_sk"]), row["code"]


@cache
def management(endpoint):
    return boto3.client("apigatewaymanagementapi", endpoint_url=endpoint)


def push_one(client, row, data):
    try:
        client.post_to_connection(ConnectionId=id_after(row["sk"]), Data=data)
        return True
    except client.exceptions.GoneException:
        delete(row)
        return False


# True if at least one of the person's ducks got it.
def push(client, user_id, message):
    data = json.dumps(message).encode()
    connections = [row for row in person_rows(user_id, "CONN#") if row["code"] == message["code"]]
    return any([push_one(client, row, data) for row in connections])


def message(user_id, code, kind, text, **extra):
    return {"from": user_id, "code": code, "kind": kind, "text": text, "time": now(), **extra}


# The duck deletes its mailbox rows when it collects them; `expires` is only a safety net.
def put_in_mailbox(to, msg):
    table.put_item(Item={
        "pk": person_key(to),
        "sk": f"MSG#{msg['code']}#{msg['time']}",
        **msg,
        "expires": expires_in(MAILBOX_SECONDS),
    })


# Straight to the duck if it is online; stored only if it is not.
def deliver(client, to, msg):
    if not push(client, to, msg):
        put_in_mailbox(to, msg)


def deliver_to_member(client, to, msg):
    if not is_member(to, msg["code"]):
        return response(400)
    deliver(client, to, msg)
    return response(200)


def connect(event, connection_id):
    query = event.get("queryStringParameters") or {}
    user_id, code = query.get("user"), query.get("code")
    if not (user_id and code and is_member(user_id, code)):
        return response(403)
    table.put_item(Item={
        "pk": person_key(user_id),
        "sk": conn_key(connection_id),
        "code": code,
        "expires": expires_in(CONNECTION_SECONDS),
        "gsi_pk": conn_key(connection_id),
        "gsi_sk": person_key(user_id),
    })
    return response(200)


def disconnect(connection_id):
    for row in connection_rows(connection_id):
        delete(row)
    return response(200)


def give_task(client, user_id, code, body):
    return deliver_to_member(client, body["to"], message(user_id, code, "task", body["title"], task_id=body["task_id"]))


def tell_status(client, user_id, code, body):
    if body["status"] not in STATUSES:
        return response(400)
    msg = message(user_id, code, "status", body["status"], task_id=body["task_id"], title=body["title"])
    return deliver_to_member(client, body["to"], msg)


def broadcast(client, user_id, code, text):
    for member in members(code):
        if member != user_id:
            deliver(client, member, message(user_id, code, "broadcast", text))
    return response(200)


def chat(client, user_id, code, body):
    if body["to"] == "team":
        return broadcast(client, user_id, code, body["text"])
    return deliver_to_member(client, body["to"], message(user_id, code, "chat", body["text"]))


ACTIONS = {"task": give_task, "status": tell_status, "chat": chat}


def handler(event, context):
    request = event["requestContext"]
    route, connection_id = request["routeKey"], request["connectionId"]
    if route == "$connect":
        return connect(event, connection_id)
    if route == "$disconnect":
        return disconnect(connection_id)
    user_id, code = sender(connection_id)
    client = management(f"https://{request['domainName']}/{request['stage']}")
    return ACTIONS[route](client, user_id, code, json.loads(event["body"]))
