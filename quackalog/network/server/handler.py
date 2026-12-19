import json
import os
import time
from datetime import datetime, timezone
from functools import cache

import boto3
from boto3.dynamodb.conditions import Key

from webhook import describe, is_news, is_signed, pusher_emails, raw_body

TEAM_INDEX = "team"
CONNECTION_SECONDS = 2 * 60 * 60
STATUSES = {"open", "done", "stuck", "rejected"}

table = boto3.resource("dynamodb").Table(os.environ["TABLE"])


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


def task_key(code, task_id):
    return f"TASK#{code}#{task_id}"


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
    except client.exceptions.GoneException:
        delete(row)


def push(client, user_id, message):
    data = json.dumps(message).encode()
    for row in person_rows(user_id, "CONN#"):
        if row["code"] == message["code"]:
            push_one(client, row, data)


def message(user_id, code, kind, text, **extra):
    return {"from": user_id, "code": code, "kind": kind, "text": text, "time": now(), **extra}


# Saved first, so a duck that is offline finds it as unread later.
def deliver(client, to, msg):
    table.put_item(Item={"pk": person_key(to), "sk": f"MSG#{msg['code']}#{msg['time']}", **msg, "read": False})
    push(client, to, msg)


def connect(event, connection_id):
    query = event.get("queryStringParameters") or {}
    user_id, code = query.get("user"), query.get("code")
    if not (user_id and code and is_member(user_id, code)):
        return response(403)
    table.put_item(Item={
        "pk": person_key(user_id),
        "sk": conn_key(connection_id),
        "code": code,
        "expires": int(time.time()) + CONNECTION_SECONDS,
        "gsi_pk": conn_key(connection_id),
        "gsi_sk": person_key(user_id),
    })
    return response(200)


def disconnect(connection_id):
    for row in connection_rows(connection_id):
        delete(row)
    return response(200)


def give_task(client, user_id, code, body):
    to, task_id, title = body["to"], body["task_id"], body["title"]
    if not is_member(to, code):
        return response(400)
    key = task_key(code, task_id)
    table.put_item(Item={
        "pk": person_key(to),
        "sk": key,
        "title": title,
        "from": user_id,
        "status": "open",
        "gsi_pk": person_key(user_id),
        "gsi_sk": key,
    })
    deliver(client, to, message(user_id, code, "task", title, task_id=task_id))
    return response(200)


def set_status(client, user_id, code, body):
    assignee, task_id, status = body["assignee"], body["task_id"], body["status"]
    row = get(person_key(assignee), task_key(code, task_id))
    if status not in STATUSES or not row or user_id not in (assignee, row["from"]):
        return response(403)
    table.update_item(
        Key={"pk": row["pk"], "sk": row["sk"]},
        UpdateExpression="SET #status = :status",
        ExpressionAttributeNames={"#status": "status"},
        ExpressionAttributeValues={":status": status},
    )
    other = row["from"] if user_id == assignee else assignee
    deliver(client, other, message(user_id, code, "status", status, task_id=task_id))
    return response(200)


def chat(client, user_id, code, body):
    to = body["to"]
    if to == "team":
        receivers, kind = [m for m in members(code) if m != user_id], "broadcast"
    elif is_member(to, code):
        receivers, kind = [to], "chat"
    else:
        return response(400)
    for receiver in receivers:
        deliver(client, receiver, message(user_id, code, kind, body["text"]))
    return response(200)


def find_pusher(user_ids, emails):
    for user_id in user_ids:
        profile = get(person_key(user_id), "PROFILE") or {}
        if emails & {email.lower() for email in profile.get("emails", [])}:
            return user_id, profile["nickname"]
    return None


# A pusher we don't know goes by their GitHub name, and the whole team is told.
def tell_team(code, push):
    team = members(code)
    login = push["pusher"]["name"]
    user_id, name = find_pusher(team, pusher_emails(push)) or (login, login)
    client = management(os.environ["PUSH_ENDPOINT"])
    for receiver in team:
        if receiver != user_id:
            deliver(client, receiver, message(user_id, code, "push", describe(push), pusher=name))


def github(event):
    body, headers = raw_body(event), event["headers"]
    if not is_signed(body, headers.get("x-hub-signature-256", ""), os.environ.get("WEBHOOK_SECRET", "")):
        return response(401)
    push = json.loads(body)
    if headers.get("x-github-event") == "push" and is_news(push):
        tell_team(event["queryStringParameters"]["code"], push)
    return response(200)


ACTIONS = {"task": give_task, "status": set_status, "chat": chat}


def handler(event, context):
    request = event["requestContext"]
    if "http" in request:
        return github(event)
    route, connection_id = request["routeKey"], request["connectionId"]
    if route == "$connect":
        return connect(event, connection_id)
    if route == "$disconnect":
        return disconnect(connection_id)
    user_id, code = sender(connection_id)
    client = management(f"https://{request['domainName']}/{request['stage']}")
    return ACTIONS[route](client, user_id, code, json.loads(event["body"]))
