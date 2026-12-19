"""Adds the team index to the DynamoDB table. One-time setup, safe to run again."""
import time

from deploy.aws import session
from quackalog.core.settings import TABLE, TEAM_INDEX

WAIT_SECONDS = 5


def string_attributes(names):
    return [{"AttributeName": name, "AttributeType": "S"} for name in names]


def team_index():
    return {
        "IndexName": TEAM_INDEX,
        "KeySchema": [{"AttributeName": "gsi_pk", "KeyType": "HASH"}, {"AttributeName": "gsi_sk", "KeyType": "RANGE"}],
        "Projection": {"ProjectionType": "ALL"},
    }


def index_status(client):
    indexes = client.describe_table(TableName=TABLE)["Table"].get("GlobalSecondaryIndexes", [])
    return next((index["IndexStatus"] for index in indexes if index["IndexName"] == TEAM_INDEX), None)


def add_team_index():
    client = session().client("dynamodb")
    if index_status(client) is None:
        client.update_table(
            TableName=TABLE,
            AttributeDefinitions=string_attributes(["gsi_pk", "gsi_sk"]),
            GlobalSecondaryIndexUpdates=[{"Create": team_index()}],
        )
    while index_status(client) != "ACTIVE":
        time.sleep(WAIT_SECONDS)
    print(f"Index {TEAM_INDEX} on {TABLE} is ACTIVE.")


if __name__ == "__main__":
    add_team_index()
