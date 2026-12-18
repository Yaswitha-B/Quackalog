from functools import cache

import boto3
from boto3.dynamodb.conditions import Key

from quackalog.core.settings import AWS_PROFILE, AWS_REGION, TABLE, TEAM_INDEX


def session():
    return boto3.Session(profile_name=AWS_PROFILE, region_name=AWS_REGION)


@cache
def table():
    return session().resource("dynamodb").Table(TABLE)


def put(item):
    table().put_item(Item=item)


def update(pk, sk, expression, field, value):
    table().update_item(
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
    return table().query(KeyConditionExpression=condition, **options)["Items"]


def person_rows(pk, prefix, **options):
    return query(Key("pk").eq(pk) & Key("sk").begins_with(prefix), **options)


def newest_person_rows(pk, prefix, limit):
    return person_rows(pk, prefix, ScanIndexForward=False, Limit=limit)


def team_rows(gsi_pk, prefix):
    return query(Key("gsi_pk").eq(gsi_pk) & Key("gsi_sk").begins_with(prefix), IndexName=TEAM_INDEX)
