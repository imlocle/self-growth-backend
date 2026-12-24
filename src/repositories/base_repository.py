import os

from aws.dynamodb_service import DynamodbService, get_dynamodb_service
from models.errors import ValidationError


class BaseRepository:
    def __init__(self, dynamodb_service: DynamodbService | None = None):
        if dynamodb_service is not None:
            self.dynamodb_service = dynamodb_service
            return

        table_name = os.getenv("SELF_GROWTH_TABLE")
        if not table_name:
            raise RuntimeError("SELF_GROWTH_TABLE env var is not set")

        self.dynamodb_service = get_dynamodb_service(table_name)

    @staticmethod
    def scope_cursor(cursor: dict[str, str], pk: str, sk_prefix: str) -> dict[str, str]:
        if cursor["pk"] != pk or not cursor["sk"].startswith(sk_prefix):
            raise ValidationError(
                "Pagination token belongs to a different collection", field="nextToken"
            )
        return cursor

    def household_pk(self, household_id: str) -> str:
        return f"HOUSEHOLD#{household_id}"

    def subject_sk(self, subject_id: str) -> str:
        return f"SUBJECT#{subject_id}"
