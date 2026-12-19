import boto3

from quackalog.core.settings import AWS_PROFILE, AWS_REGION

TAGS = {"project": "quackalog"}


def session():
    return boto3.Session(profile_name=AWS_PROFILE, region_name=AWS_REGION)
