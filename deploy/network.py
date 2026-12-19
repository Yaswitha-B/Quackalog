"""Creates or updates the duckling network in AWS. Safe to run again."""
import io
import json
import time
import zipfile
from pathlib import Path

from deploy.aws import TAGS, session
from deploy.table import ensure_table
from quackalog.core.settings import AWS_REGION, TABLE

NAME = "quackalog-network"
ROLE = "quackalog-network-role"
STAGE = "prod"
ROUTES = ["$connect", "$disconnect", "task", "status", "chat", "ask"]
# Requests a second, so a stranger can't run up the bill.
LIMITS = {"ThrottlingRateLimit": 20, "ThrottlingBurstLimit": 40}
LOGS_POLICY = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
SERVER_FILES = Path(__file__).parent.parent / "quackalog" / "network" / "server"
TABLE_ACTIONS = ["dynamodb:Query", "dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:DeleteItem"]
ROLE_RETRIES = 10
RETRY_SECONDS = 3

aws = session()
iam = aws.client("iam")
functions = aws.client("lambda")
gateway = aws.client("apigatewayv2")
dynamodb = aws.client("dynamodb")
ACCOUNT = aws.client("sts").get_caller_identity()["Account"]


def arn(service, resource):
    return f"arn:aws:{service}:{AWS_REGION}:{ACCOUNT}:{resource}"


def allow(actions, resources):
    return {"Effect": "Allow", "Action": actions, "Resource": resources}


def policy(statement):
    return json.dumps({"Version": "2012-10-17", "Statement": [statement]})


def find(items, field, value):
    return next((item for item in items if item[field] == value), None)


def ensure_api():
    api = find(gateway.get_apis()["Items"], "Name", NAME)
    if api is None:
        api = gateway.create_api(Name=NAME, ProtocolType="WEBSOCKET", RouteSelectionExpression="$request.body.action", Tags=TAGS)
    return api["ApiId"]


def create_role():
    trust = policy({"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"})
    iam.create_role(RoleName=ROLE, AssumeRolePolicyDocument=trust, Tags=[{"Key": key, "Value": value} for key, value in TAGS.items()])


def ensure_role(api_id):
    try:
        iam.get_role(RoleName=ROLE)
    except iam.exceptions.NoSuchEntityException:
        create_role()
    table = arn("dynamodb", f"table/{TABLE}")
    iam.attach_role_policy(RoleName=ROLE, PolicyArn=LOGS_POLICY)
    iam.put_role_policy(RoleName=ROLE, PolicyName="table", PolicyDocument=policy(allow(TABLE_ACTIONS, [table, f"{table}/index/*"])))
    push = arn("execute-api", f"{api_id}/{STAGE}/POST/@connections/*")
    iam.put_role_policy(RoleName=ROLE, PolicyName="push", PolicyDocument=policy(allow(["execute-api:ManageConnections"], [push])))


def zipped_server():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for file in SERVER_FILES.glob("*.py"):
            archive.write(file, file.name)
    return buffer.getvalue()


def create_function(code):
    functions.create_function(
        FunctionName=NAME,
        Runtime="python3.13",
        Role=f"arn:aws:iam::{ACCOUNT}:role/{ROLE}",
        Handler="handler.handler",
        Code={"ZipFile": code},
        Timeout=10,
        Environment={"Variables": {"TABLE": TABLE}},
        Tags=TAGS,
    )


# A new IAM role takes a few seconds before Lambda can use it.
def create_function_when_role_is_ready(code):
    for _ in range(ROLE_RETRIES):
        try:
            return create_function(code)
        except functions.exceptions.InvalidParameterValueException as error:
            last_error = error
            time.sleep(RETRY_SECONDS)
    raise last_error


def ensure_function():
    code = zipped_server()
    try:
        functions.update_function_code(FunctionName=NAME, ZipFile=code)
    except functions.exceptions.ResourceNotFoundException:
        create_function_when_role_is_ready(code)
    functions.get_waiter("function_active_v2").wait(FunctionName=NAME)
    functions.get_waiter("function_updated_v2").wait(FunctionName=NAME)


def ensure_integration(api_id):
    existing = gateway.get_integrations(ApiId=api_id)["Items"]
    if existing:
        return existing[0]["IntegrationId"]
    function = arn("lambda", f"function:{NAME}")
    uri = f"arn:aws:apigateway:{AWS_REGION}:lambda:path/2015-03-31/functions/{function}/invocations"
    return gateway.create_integration(ApiId=api_id, IntegrationType="AWS_PROXY", IntegrationUri=uri)["IntegrationId"]


def ensure_routes(api_id, integration_id):
    existing = gateway.get_routes(ApiId=api_id)["Items"]
    for route in ROUTES:
        if find(existing, "RouteKey", route) is None:
            gateway.create_route(ApiId=api_id, RouteKey=route, Target=f"integrations/{integration_id}")


def ensure_stage(api_id):
    if find(gateway.get_stages(ApiId=api_id)["Items"], "StageName", STAGE) is None:
        gateway.create_stage(ApiId=api_id, StageName=STAGE, AutoDeploy=True, Tags=TAGS)
    gateway.update_stage(ApiId=api_id, StageName=STAGE, DefaultRouteSettings=LIMITS)


def ensure_permission(api_id):
    try:
        functions.add_permission(
            FunctionName=NAME,
            StatementId=f"api-gateway-{api_id}",
            Action="lambda:InvokeFunction",
            Principal="apigateway.amazonaws.com",
            SourceArn=arn("execute-api", f"{api_id}/*"),
        )
    except functions.exceptions.ResourceConflictException:
        pass


def ensure_ttl():
    status = dynamodb.describe_time_to_live(TableName=TABLE)["TimeToLiveDescription"]["TimeToLiveStatus"]
    if status == "DISABLED":
        dynamodb.update_time_to_live(TableName=TABLE, TimeToLiveSpecification={"Enabled": True, "AttributeName": "expires"})


def deploy():
    ensure_table()
    api_id = ensure_api()
    ensure_role(api_id)
    ensure_function()
    ensure_permission(api_id)
    ensure_routes(api_id, ensure_integration(api_id))
    ensure_stage(api_id)
    ensure_ttl()
    print(f"wss://{api_id}.execute-api.{AWS_REGION}.amazonaws.com/{STAGE}")


if __name__ == "__main__":
    deploy()
