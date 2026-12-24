"""Exercise Lambda entry points, authorization and DynamoDB contracts offline."""

import base64
import json
from datetime import UTC, datetime, timedelta, timezone
from unittest.mock import Mock, patch

import boto3
import pytest
from botocore.stub import Stubber
from scripts.demo import DEMO_USER, invoke, run_demo, simulated_table

from handlers.auth.login import lambda_handler as login
from handlers.habit_events.create_habit_event import lambda_handler as create_event
from handlers.habit_events.get_all_habit_events import lambda_handler as list_events
from handlers.habits.create_habit import lambda_handler as create_habit
from handlers.habits.get_all_habit import lambda_handler as list_habits
from handlers.habits.get_habit import lambda_handler as get_habit
from handlers.household_members.create_member import lambda_handler as create_member
from handlers.household_members.delete_member import lambda_handler as delete_member
from handlers.household_subjects.create_subject import lambda_handler as create_subject
from handlers.household_subjects.get_all_subjects import lambda_handler as list_subjects
from handlers.households.create_household import lambda_handler as create_household
from handlers.households.delete_household import lambda_handler as delete_household
from handlers.households.update_household import lambda_handler as update_household
from handlers.todos.create_todo import lambda_handler as create_todo
from handlers.user_profile.create_user_profile import lambda_handler as create_profile
from handlers.user_profile.get_user_profile import lambda_handler as get_profile
from models.enum import HabitCounterEnum
from services.habit_analytics_service import HabitAnalyticsService
from utils.helper import encode_next_token, habit_period_key, parse_iso


@pytest.fixture
def scope():
    with simulated_table() as table:
        status, household = invoke(create_household, {"name": "Synthetic household"})
        assert status == 201
        path = {"householdId": household["id"]}
        status, subject = invoke(create_subject, {"type": "self"}, path=path)
        assert status == 201
        path["subjectId"] = subject["id"]
        yield table, path


def test_demo():
    assert run_demo() == {
        "Create profile": 201,
        "Create household": 201,
        "Create subject": 201,
        "Create habit": 201,
        "Record completion": 201,
        "Read analytics": 200,
        "Reject invalid habit": 400,
    }


@pytest.mark.parametrize(
    "claims", [None, {"username": "demo-user"}, {"sub": 4}, {"sub": " "}]
)
def test_requires_sub_from_authorizer(claims):
    response = create_profile(
        {
            "headers": {"Authorization": "Bearer synthetic-token"},
            "requestContext": {"authorizer": {"jwt": {"claims": claims}}},
            "body": '{"username":"synthetic","userId":"demo-user"}',
        },
        None,
    )
    assert response["statusCode"] == 401
    assert json.loads(response["body"])["error"] == "AUTHENTICATION_ERROR"


@pytest.mark.parametrize(
    ("body", "encoded"),
    [
        ("{", False),
        ("[]", False),
        ("null", False),
        ("wrong base64!", True),
        ('{"displayName":"one","display_name":"two"}', False),
    ],
)
def test_rejects_invalid_bodies(body, encoded):
    with simulated_table():
        response = create_household(
            {
                "requestContext": {
                    "authorizer": {"jwt": {"claims": {"sub": DEMO_USER}}}
                },
                "body": body,
                "isBase64Encoded": encoded,
            },
            None,
        )
    assert response["statusCode"] == 400
    assert json.loads(response["body"])["details"]["field"] == "body"


def test_accepts_base64_json_body():
    with simulated_table():
        response = create_household(
            {
                "requestContext": {
                    "authorizer": {"jwt": {"claims": {"sub": DEMO_USER}}}
                },
                "body": base64.b64encode(b'{"name":"Synthetic"}').decode(),
                "isBase64Encoded": True,
            },
            None,
        )
    assert response["statusCode"] == 201
    assert json.loads(response["body"])["name"] == "Synthetic"


def test_unexpected_errors_are_sanitized(scope, caplog, monkeypatch):
    _, path = scope
    monkeypatch.setenv("ENVIRONMENT", "dev")
    with patch("controllers.habit_controller.HabitService") as service:
        service.return_value.create.side_effect = RuntimeError(
            "private-exception-value"
        )
        status, body = invoke(create_habit, {"title": "Read"}, path=path)
    assert (status, body) == (
        500,
        {"error": "INTERNAL_SERVER_ERROR", "message": "An unexpected error occurred"},
    )
    assert "RuntimeError" in caplog.text
    assert "private-exception-value" not in caplog.text


def test_profile_isolated_and_conflicts_are_atomic():
    with simulated_table():
        status, profile = invoke(
            create_profile, {"username": "synthetic", "id": "someone-else"}
        )
        assert status == 201
        assert profile["id"] == DEMO_USER
        assert invoke(get_profile, user="someone-else")[0] == 404
        assert invoke(create_profile, {"username": "replacement"})[0] == 409
        assert invoke(get_profile)[1]["username"] == "synthetic"


def test_household_and_subject_access(scope):
    _, path = scope
    assert (
        invoke(create_todo, {"title": "Synthetic"}, path=path, user="outsider")[0]
        == 403
    )
    assert (
        invoke(
            create_todo, {"title": "Synthetic"}, path={**path, "subjectId": "missing"}
        )[0]
        == 404
    )
    assert invoke(create_todo, {"title": "Synthetic"}, path=path)[0] == 201
    assert invoke(delete_household, path=path)[0] == 204
    assert invoke(list_subjects, path=path)[0] == 404


def test_member_management_permissions(scope):
    _, path = scope
    admin = {"userId": "synthetic-admin", "role": "admin"}
    member = {"userId": "synthetic-member", "role": "member"}
    assert invoke(create_member, admin, path=path)[0] == 201
    assert invoke(create_member, admin, path=path)[0] == 409
    assert invoke(create_member, member, path=path, user=admin["userId"])[0] == 201
    assert (
        invoke(create_member, {"userId": "new-owner", "role": "owner"}, path=path)[0]
        == 403
    )
    assert (
        invoke(
            create_member,
            {"userId": "new-admin", "role": "admin"},
            path=path,
            user=admin["userId"],
        )[0]
        == 403
    )
    assert (
        invoke(
            create_member,
            {"userId": "new-member", "role": "member"},
            path=path,
            user=member["userId"],
        )[0]
        == 403
    )
    assert (
        invoke(delete_member, path={**path, "userId": DEMO_USER}, user=admin["userId"])[
            0
        ]
        == 403
    )
    assert (
        invoke(update_household, {"name": "Changed"}, path=path, user=admin["userId"])[
            0
        ]
        == 403
    )
    assert invoke(list_subjects, path=path, user=member["userId"])[0] == 200
    assert (
        invoke(
            delete_member,
            path={**path, "userId": member["userId"]},
            user=admin["userId"],
        )[0]
        == 204
    )
    assert invoke(list_subjects, path=path, user=member["userId"])[0] == 403


def test_duplicate_event_does_not_affect_habit_or_subject_lists(scope):
    _, path = scope
    status, habit = invoke(create_habit, {"title": "Read"}, path=path)
    assert status == 201
    habit_path = {**path, "habitId": habit["id"]}
    status, event = invoke(create_event, {"status": "done"}, path=habit_path)
    assert status == 201
    assert event["status"] == "done"
    assert invoke(create_event, {"status": "failed"}, path=habit_path)[0] == 409
    assert invoke(get_habit, path=habit_path)[1]["id"] == habit["id"]
    assert [item["id"] for item in invoke(list_habits, path=path)[1]["items"]] == [
        habit["id"]
    ]
    assert [item["id"] for item in invoke(list_subjects, path=path)[1]["items"]] == [
        path["subjectId"]
    ]


def test_habit_pagination_keeps_filtered_empty_pages_and_token(scope):
    table, path = scope
    pk = f"HOUSEHOLD#{path['householdId']}"
    for habit_id, status in [("a", "archived"), ("b", "active")]:
        sk = f"SUBJECT#{path['subjectId']}#HABIT#{habit_id}"
        table.put_item(
            Item={
                "pk": pk,
                "sk": sk,
                "id": habit_id,
                "household_id": path["householdId"],
                "subject_id": path["subjectId"],
                "title": "Read",
                "counter": "daily",
                "type": "build",
                "status": status,
                "date_created": "2025-01-01T00:00:00Z",
                "date_modified": "2025-01-01T00:00:00Z",
            }
        )
    query = {"limit": "1", "status": "active"}
    status, first = invoke(list_habits, path=path, query=query)
    assert status == 200
    assert first["items"] == []
    assert first["nextToken"]
    status, second = invoke(
        list_habits, path=path, query={**query, "nextToken": first["nextToken"]}
    )
    assert status == 200
    assert [item["id"] for item in second["items"]] == ["b"]
    wrong_scope = encode_next_token(
        {"pk": "HOUSEHOLD#another", "sk": "SUBJECT#other#HABIT#b"}
    )
    assert invoke(list_habits, path=path, query={"nextToken": wrong_scope})[0] == 400


def test_analytics_reads_all_pages_and_handles_calendar_boundaries(
    test_habit_data,
    test_habit_event_data,
    mock_access_service,
):
    habit_repo = Mock()
    habit_repo.get.return_value = {**test_habit_data, "counter": "monthly"}
    event_repo = Mock()
    cursor = {"pk": "household", "sk": "event"}
    event_repo.get_all.side_effect = [
        {
            "items": [{**test_habit_event_data, "period_key": "2024-01"}],
            "lastEvaluatedKey": cursor,
        },
        {
            "items": [
                {**test_habit_event_data, "period_key": "2024-02"},
                {**test_habit_event_data, "period_key": "2024-03"},
            ]
        },
    ]
    service = HabitAnalyticsService(
        event_repo=event_repo, habit_repo=habit_repo, access_service=mock_access_service
    )
    stats = service.get_analytics("user", "household", "subject", "habit")
    assert stats["total_events"] == stats["longest_streak"] == 3
    assert event_repo.get_all.call_args.kwargs["next_token"] == cursor
    assert (
        service._current_streak(
            ["2024-01", "2024-02"],
            HabitCounterEnum.MONTHLY,
            datetime(2024, 3, 31, tzinfo=UTC),
        )
        == 2
    )
    boundary = datetime(2021, 1, 3, 17, tzinfo=timezone(timedelta(hours=-8)))
    assert habit_period_key(HabitCounterEnum.WEEKLY, boundary) == "2021-W01"
    assert habit_period_key(HabitCounterEnum.DAILY, boundary) == "2021-01-04"
    assert parse_iso("2024-01-01T00:00:00") == parse_iso("2024-01-01T00:00:00Z")


@pytest.mark.parametrize(
    ("service_error", "expected_status"),
    [
        ("NotAuthorizedException", 401),
        ("UserNotConfirmedException", 400),
        ("InternalErrorException", 502),
    ],
)
def test_cognito_login_errors(service_error, expected_status):
    client = boto3.client("cognito-idp")
    with (
        Stubber(client) as stub,
        patch("aws.cognito_service.get_cognito_client", return_value=client),
    ):
        stub.add_client_error(
            "initiate_auth", service_error, service_message="private-service-message"
        )
        status, body = invoke(
            login, {"email": "demo@example.invalid", "password": "synthetic-password"}
        )
        assert status == expected_status
        assert "private-service-message" not in json.dumps(body)
        stub.assert_no_pending_responses()


def test_login_rejects_non_string_password():
    with simulated_table():
        status, body = invoke(login, {"username": "synthetic", "password": 1234})
        assert status == 400
        assert body["details"]["field"] == "password"


def test_household_transaction_cancels_when_owner_key_exists():
    from models.errors import ConflictError
    from services.household_service import HouseholdService

    with simulated_table() as table:
        pk = "HOUSEHOLD#transaction-test"
        table.put_item(Item={"pk": pk, "sk": f"MEMBER#{DEMO_USER}", "role": "member"})
        with pytest.raises(ConflictError):
            HouseholdService().create(
                DEMO_USER, "transaction-test", {"name": "Synthetic"}
            )
        assert "Item" not in table.get_item(Key={"pk": pk, "sk": "META#HOUSEHOLD"})
        assert (
            table.get_item(Key={"pk": pk, "sk": f"MEMBER#{DEMO_USER}"})["Item"]["role"]
            == "member"
        )


def test_legacy_subject_loads_and_update_preserves_stored_attributes(scope):
    from decimal import Decimal

    from handlers.household_subjects.update_subject import (
        lambda_handler as update_subject,
    )

    table, path = scope
    key = {"pk": f"HOUSEHOLD#{path['householdId']}", "sk": "SUBJECT#legacy"}
    table.put_item(
        Item={
            **key,
            "id": "legacy",
            "household_id": path["householdId"],
            "entity": "Subject",
            "type": "self",
            "date_created": "2025-01-01T00:00:00Z",
            "date_modified": "2025-01-01T00:00:00Z",
            "points": Decimal("1.5"),
            "level": Decimal("1"),
        }
    )
    status, subject = invoke(
        update_subject,
        {"displayName": "Renamed"},
        path={**path, "subjectId": "legacy"},
    )
    assert status == 200
    assert subject["createdByUserId"] is None
    assert subject["displayName"] == "Renamed"
    item = table.get_item(Key=key)["Item"]
    assert item["points"] == Decimal("1.5")
    assert item["level"] == Decimal("1")
    assert "created_by_user_id" not in item


def test_missing_body_reports_required_field():
    with simulated_table():
        status, body = invoke(create_household)
    assert status == 400
    assert body["details"]["field"] == "name"


def test_login_preserves_token_response():
    client = boto3.client("cognito-idp")
    with (
        Stubber(client) as stub,
        patch("aws.cognito_service.get_cognito_client", return_value=client),
    ):
        stub.add_response(
            "initiate_auth",
            {
                "AuthenticationResult": {
                    "AccessToken": "synthetic-access",
                    "IdToken": "synthetic-id",
                    "RefreshToken": "synthetic-refresh",
                    "ExpiresIn": 3600,
                    "TokenType": "Bearer",
                }
            },
        )
        status, body = invoke(
            login, {"email": "demo@example.invalid", "password": "synthetic-password"}
        )
        assert status == 200
        assert body == {
            "accessToken": "synthetic-access",
            "idToken": "synthetic-id",
            "refreshToken": "synthetic-refresh",
            "expiresIn": 3600,
            "expiresTn": 3600,
            "tokenType": "Bearer",
        }
        stub.assert_no_pending_responses()


def test_update_habit_counter_preserves_history_and_difficulty(scope):
    from handlers.habit_events.get_habit_analytics import (
        lambda_handler as get_analytics,
    )
    from handlers.habits.delete_habit import lambda_handler as delete_habit
    from handlers.habits.update_habit import lambda_handler as update_habit
    from handlers.households.get_all_households import lambda_handler as list_households

    _, path = scope
    assert invoke(list_events, path={**path, "habitId": "missing"})[0] == 404
    status, households = invoke(list_households)
    assert status == 200
    assert [household["id"] for household in households["items"]] == [
        path["householdId"]
    ]
    assert invoke(list_households, user="other-user")[1]["items"] == []

    status, habit = invoke(
        create_habit, {"title": "Read", "counter": "daily"}, path=path
    )
    assert status == 201
    habit_path = {**path, "habitId": habit["id"]}
    assert invoke(create_event, {"status": "done"}, path=habit_path)[0] == 201
    status, updated = invoke(
        update_habit, {"counter": "weekly", "difficulty": "hard"}, path=habit_path
    )
    assert status == 200
    assert updated["difficulty"] == "hard"
    assert updated["counter"] == "weekly"
    assert invoke(create_event, {"status": "done"}, path=habit_path)[0] == 201
    status, stats = invoke(get_analytics, path=habit_path)
    assert status == 200
    assert stats["totalEvents"] == 2
    assert stats["longestStreak"] == 1
    assert invoke(delete_habit, path=habit_path)[0] == 204
    assert invoke(create_event, {"status": "done"}, path=habit_path)[0] == 404
