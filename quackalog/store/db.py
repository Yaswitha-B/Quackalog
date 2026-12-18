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


def add_to_set(pk, sk, field, value):
    table().update_item(
        Key={"pk": pk, "sk": sk},
        UpdateExpression="ADD #field :value",
        ExpressionAttributeNames={"#field": field},
        ExpressionAttributeValues={":value": {value}},
    )


def query(condition, **options):
    return table().query(KeyConditionExpression=condition, **options)["Items"]


def person_rows(pk, prefix):
    return query(Key("pk").eq(pk) & Key("sk").begins_with(prefix))


def team_rows(gsi_pk, prefix):
    return query(Key("gsi_pk").eq(gsi_pk) & Key("gsi_sk").begins_with(prefix), IndexName=TEAM_INDEX)
