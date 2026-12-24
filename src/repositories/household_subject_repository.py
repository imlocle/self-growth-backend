from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict

from botocore.exceptions import ClientError

from models.errors import NotFoundError
from models.household_subject import HouseholdSubject
from repositories.base_repository import BaseRepository
from utils.helper import utc_now_iso

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.type_defs import (
        DeleteItemInputTableDeleteItemTypeDef,
        GetItemInputTableGetItemTypeDef,
        PutItemInputTablePutItemTypeDef,
        QueryInputTableQueryTypeDef,
    )


class HouseholdSubjectRepository(BaseRepository):
    def create(self, subject: HouseholdSubject) -> None:
        put_params: PutItemInputTablePutItemTypeDef = {
            "Item": {
                "pk": f"HOUSEHOLD#{subject.household_id}",
                "sk": f"SUBJECT#{subject.id}",
                **subject.to_dynamo(),
            }
        }
        self.dynamodb_service.put(put_params)

    def get(self, household_id: str, subject_id: str) -> Dict[str, Any] | None:
        get_params: GetItemInputTableGetItemTypeDef = {
            "Key": {"pk": f"HOUSEHOLD#{household_id}", "sk": f"SUBJECT#{subject_id}"},
            "ConsistentRead": True,
        }
        return self.dynamodb_service.get(get_params)

    def get_all(self, household_id: str) -> Dict:
        query_params: QueryInputTableQueryTypeDef = {
            "KeyConditionExpression": "#pk = :pk AND begins_with(#sk, :sk)",
            "FilterExpression": "#entity = :entity",
            "ExpressionAttributeNames": {"#pk": "pk", "#sk": "sk", "#entity": "entity"},
            "ExpressionAttributeValues": {
                ":pk": f"HOUSEHOLD#{household_id}",
                ":sk": "SUBJECT#",
                ":entity": "Subject",
            },
        }
        return {
            "items": list(
                self.dynamodb_service.iter_items(
                    self.dynamodb_service.query, query_params
                )
            )
        }

    def update(self, subject: HouseholdSubject, changes: dict[str, Any]) -> None:
        subject.date_modified = utc_now_iso()
        attributes = {**changes, "date_modified": subject.date_modified}
        names = {f"#{key}": key for key in attributes}
        values = {f":{key}": value for key, value in attributes.items()}
        assignments = ", ".join(f"#{key} = :{key}" for key in attributes)
        try:
            self.dynamodb_service.update(
                {
                    "Key": {
                        "pk": self.household_pk(subject.household_id),
                        "sk": self.subject_sk(subject.id),
                    },
                    "ConditionExpression": "attribute_exists(pk)",
                    "UpdateExpression": f"SET {assignments}",
                    "ExpressionAttributeNames": names,
                    "ExpressionAttributeValues": values,
                }
            )
        except ClientError as error:
            if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                raise NotFoundError(
                    "Subject not found", resource_type="subject"
                ) from error
            raise

    def delete(self, household_id: str, subject_id: str) -> None:
        delete_params: DeleteItemInputTableDeleteItemTypeDef = {
            "Key": {"pk": f"HOUSEHOLD#{household_id}", "sk": f"SUBJECT#{subject_id}"}
        }
        self.dynamodb_service.delete(delete_params)
