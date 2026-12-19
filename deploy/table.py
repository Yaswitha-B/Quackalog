"""Creates the DynamoDB table with its team index. Safe to run again."""
from deploy.aws import TAGS, session
from quackalog.core.settings import TABLE, TEAM_INDEX


def string_attributes(names):
    return [{"AttributeName": name, "AttributeType": "S"} for name in names]


def key(partition, sort):
    return [{"AttributeName": partition, "KeyType": "HASH"}, {"AttributeName": sort, "KeyType": "RANGE"}]


def team_index():
    return {"IndexName": TEAM_INDEX, "KeySchema": key("gsi_pk", "gsi_sk"), "Projection": {"ProjectionType": "ALL"}}


def create_table(client):
    client.create_table(
        TableName=TABLE,
        AttributeDefinitions=string_attributes(["pk", "sk", "gsi_pk", "gsi_sk"]),
        KeySchema=key("pk", "sk"),
        GlobalSecondaryIndexes=[team_index()],
        BillingMode="PAY_PER_REQUEST",
        Tags=[{"Key": name, "Value": value} for name, value in TAGS.items()],
    )


def table_exists(client):
    try:
        return bool(client.describe_table(TableName=TABLE))
    except client.exceptions.ResourceNotFoundException:
        return False


def ensure_table():
    client = session().client("dynamodb")
    if not table_exists(client):
        create_table(client)
        client.get_waiter("table_exists").wait(TableName=TABLE)
