import json
import time

from asks import answer, reply_to, sign_up
from checks import Refused
from messages import chat, give_task, management, response, send, tell_status
from people import has_token
from rows import conn_key, delete, expires_in, id_after, index_rows, is_member, person_key, put

CONNECTION_SECONDS = 2 * 60 * 60
LOOKUP_TRIES = 10
LOOKUP_SECONDS = 0.1
MESSAGES = {"task": give_task, "status": tell_status, "chat": chat}


def connection_rows(connection_id):
    return index_rows(conn_key(connection_id), "PERSON#")


# The sender comes from the connection, never from the message body. The index
# can be a moment behind a connection that was only just made, so it looks again.
def sender(connection_id):
    for _ in range(LOOKUP_TRIES):
        for row in connection_rows(connection_id):
            return id_after(row["gsi_sk"]), row["code"]
        time.sleep(LOOKUP_SECONDS)
    return None, None


def token_from(event):
    headers = {name.lower(): value for name, value in (event.get("headers") or {}).items()}
    return headers.get("authorization", "").removeprefix("Bearer ")


def may_connect(user_id, token, code):
    return has_token(user_id, token) and (code is None or is_member(user_id, code))


def save_connection(user_id, code, connection_id):
    put(user_id, conn_key(connection_id), code=code, expires=expires_in(CONNECTION_SECONDS),
        gsi_pk=conn_key(connection_id), gsi_sk=person_key(user_id))


# A duck with no user yet may connect too, but all it can do is sign up.
def connect(event, connection_id):
    query = event.get("queryStringParameters") or {}
    user_id, code = query.get("user"), query.get("code")
    if user_id is None:
        return response(200)
    if not may_connect(user_id, token_from(event), code):
        return response(403)
    save_connection(user_id, code, connection_id)
    return response(200)


def disconnect(connection_id):
    for row in connection_rows(connection_id):
        delete(row["pk"], row["sk"])
    return response(200)


def ask(client, connection_id, body):
    if body.get("do") == "sign_up":
        reply = reply_to(body, sign_up, body)
    else:
        reply = reply_to(body, answer, *sender(connection_id), body)
    send(client, connection_id, reply)
    return response(200)


def pass_on(client, connection_id, route, body):
    user_id, code = sender(connection_id)
    if code is None:
        return response(403)
    try:
        return MESSAGES[route](client, user_id, code, body)
    except Refused as error:
        print(f"Refused: {error}")
        return response(400)


def handler(event, context):
    request = event["requestContext"]
    route, connection_id = request["routeKey"], request["connectionId"]
    if route == "$connect":
        return connect(event, connection_id)
    if route == "$disconnect":
        return disconnect(connection_id)
    client = management(f"https://{request['domainName']}/{request['stage']}")
    body = json.loads(event["body"])
    return ask(client, connection_id, body) if route == "ask" else pass_on(client, connection_id, route, body)
