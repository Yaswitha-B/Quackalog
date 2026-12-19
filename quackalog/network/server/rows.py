import os
import time
from datetime import datetime, timezone

import boto3
from boto3.dynamodb.conditions import Key

TEAM_INDEX = "team"
PROFILE = "PROFILE"

table = boto3.resource("dynamodb").Table(os.environ["TABLE"])


def expires_in(seconds):
    return int(time.time()) + seconds


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def id_after(key):
    return key.split("#", 1)[1]


def person_key(user_id):
    return f"PERSON#{user_id}"


def team_key(code):
    return f"REPO#{code}"


def conn_key(connection_id):
    return f"CONN#{connection_id}"


def message_key(code, time=""):
    return f"MSG#{code}#{time}"


def rows(condition, **options):
    return table.query(KeyConditionExpression=condition, **options)["Items"]


# Read as they are right now, so a message just collected is never handed out twice.
def person_rows(user_id, prefix):
    return rows(Key("pk").eq(person_key(user_id)) & Key("sk").begins_with(prefix), ConsistentRead=True)


def index_rows(gsi_pk, prefix, **options):
    return rows(Key("gsi_pk").eq(gsi_pk) & Key("gsi_sk").begins_with(prefix), IndexName=TEAM_INDEX, **options)


def get(user_id, sk):
    return table.get_item(Key={"pk": person_key(user_id), "sk": sk}).get("Item")


def put(user_id, sk, **fields):
    table.put_item(Item={"pk": person_key(user_id), "sk": sk, **fields})


def delete(pk, sk):
    table.delete_item(Key={"pk": pk, "sk": sk})


def update_profile(user_id, expression, field, value):
    table.update_item(
        Key={"pk": person_key(user_id), "sk": PROFILE},
        UpdateExpression=expression,
        ExpressionAttributeNames={"#field": field},
        ExpressionAttributeValues={":value": value},
    )


def is_member(user_id, code):
    return get(user_id, team_key(code)) is not None


def member_rows(code):
    return index_rows(team_key(code), "MEMBER#")


def nickname(user_id):
    return get(user_id, PROFILE)["nickname"]
