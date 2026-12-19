from functools import cache

import boto3
from boto3.dynamodb.conditions import Key

from quackalog.core.settings import AWS_PROFILE, AWS_REGION, TABLE, TEAM_INDEX


def session():
    return boto3.Session(profile_name=AWS_PROFILE, region_name=AWS_REGION)


@cache
def table():
    return session().resource("dynamodb").Table(TABLE)


# Tables can't be shared between threads, but their client can, and the brain reads in parallel.
def call(action, **details):
    return getattr(table().meta.client, action)(TableName=TABLE, **details)


def put(item):
    call("put_item", Item=item)


def get(pk, sk):
    return call("get_item", Key={"pk": pk, "sk": sk}).get("Item")


def delete(pk, sk):
    call("delete_item", Key={"pk": pk, "sk": sk})


def update(pk, sk, expression, field, value):
    call(
        "update_item",
        Key={"pk": pk, "sk": sk},
        UpdateExpression=expression,
        ExpressionAttributeNames={"#field": field},
        ExpressionAttributeValues={":value": value},
    )


def add_to_set(pk, sk, field, value):
    update(pk, sk, "ADD #field :value", field, {value})


def set_field(pk, sk, field, value):
    update(pk, sk, "SET #field = :value", field, value)


def query(condition, **options):
    return call("query", KeyConditionExpression=condition, **options)["Items"]


# Options for a query that wants only the last few rows.
def newest(limit):
    return {"ScanIndexForward": False, "Limit": limit}


def person_rows(pk, prefix, **options):
    return query(Key("pk").eq(pk) & Key("sk").begins_with(prefix), **options)


# A space sorts before every character used in our keys, so `after` itself is left out.
def person_rows_after(pk, prefix, after):
    return query(Key("pk").eq(pk) & Key("sk").between(f"{after or prefix} ", f"{prefix}~"))


def team_rows(gsi_pk, prefix, **options):
    return query(Key("gsi_pk").eq(gsi_pk) & Key("gsi_sk").begins_with(prefix), IndexName=TEAM_INDEX, **options)
