"""Run the deployed handler entry points against an in-memory DynamoDB table."""

import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from unittest.mock import patch

import boto3
from botocore.httpsession import URLLib3Session
from moto import mock_aws

from aws.cognito_service import get_cognito_client
from aws.dynamodb_service import get_dynamodb_service
from handlers.habit_events.create_habit_event import lambda_handler as create_event
from handlers.habit_events.get_habit_analytics import lambda_handler as analytics
from handlers.habits.create_habit import lambda_handler as create_habit
from handlers.household_subjects.create_subject import lambda_handler as create_subject
from handlers.households.create_household import lambda_handler as create_household
from handlers.user_profile.create_user_profile import lambda_handler as create_profile

DEMO_USER = "demo-user"


@contextmanager
def simulated_table() -> Iterator:
    env = {
        "SELF_GROWTH_TABLE": "self-growth-synthetic",
        "COGNITO_CLIENT_ID": "synthetic-client",
        "AWS_DEFAULT_REGION": "us-west-1",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_CONFIG_FILE": os.devnull,
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
    }
    with (
        patch.dict(os.environ, env, clear=True),
        patch.object(
            URLLib3Session, "send", side_effect=AssertionError("Unmocked AWS request")
        ),
        mock_aws(),
    ):
        get_dynamodb_service.cache_clear()
        get_cognito_client.cache_clear()
        try:
            yield boto3.resource("dynamodb").create_table(
                TableName=env["SELF_GROWTH_TABLE"],
                KeySchema=[
                    {"AttributeName": "pk", "KeyType": "HASH"},
                    {"AttributeName": "sk", "KeyType": "RANGE"},
                ],
                AttributeDefinitions=[
                    {"AttributeName": "pk", "AttributeType": "S"},
                    {"AttributeName": "sk", "AttributeType": "S"},
                ],
                BillingMode="PAY_PER_REQUEST",
            )
        finally:
            get_dynamodb_service.cache_clear()
            get_cognito_client.cache_clear()


def invoke(
    handler,
    body: dict[str, Any] | None = None,
    *,
    user: str = DEMO_USER,
    path: dict[str, str] | None = None,
    query: dict[str, str] | None = None,
) -> tuple[int, dict[str, Any]]:
    event = {
        "version": "2.0",
        "requestContext": {"authorizer": {"jwt": {"claims": {"sub": user}}}},
        "pathParameters": path,
        "queryStringParameters": query,
        "body": json.dumps(body) if body is not None else None,
    }
    response = handler(event, None)
    return response["statusCode"], json.loads(response["body"] or "{}")


def run_demo() -> dict[str, int]:
    print("Local simulation using Moto DynamoDB and synthetic API Gateway claims.")
    results = {}

    def step(label, handler, expected, **event_fields):
        status, body = invoke(handler, **event_fields)
        if status != expected:
            raise RuntimeError(
                f"{label}: expected HTTP {expected}, got {status} {body}"
            )
        print(f"{label}: HTTP {status}")
        results[label] = status
        return body

    with simulated_table():
        step("Create profile", create_profile, 201, body={"username": "demo_user"})
        household = step(
            "Create household", create_household, 201, body={"name": "Demo"}
        )
        path = {"householdId": household["id"]}
        subject = step(
            "Create subject",
            create_subject,
            201,
            path=path,
            body={"type": "self", "displayName": "Demo member"},
        )
        path["subjectId"] = subject["id"]
        habit = step(
            "Create habit",
            create_habit,
            201,
            path=path,
            body={"title": "Read for twenty minutes", "counter": "daily"},
        )
        path["habitId"] = habit["id"]
        step("Record completion", create_event, 201, path=path, body={"status": "done"})
        stats = step("Read analytics", analytics, 200, path=path)
        if stats["totalEvents"] != 1 or stats["distribution"]["done"] != 1:
            raise RuntimeError("Expected exactly one recorded completion")
        print(f"Recorded completions: {stats['distribution']['done']}")
        failure = step(
            "Reject invalid habit",
            create_habit,
            400,
            path=path,
            body={"counter": "daily"},
        )
        print(f"Validation result: {failure['message']}")
    return results


if __name__ == "__main__":
    run_demo()
