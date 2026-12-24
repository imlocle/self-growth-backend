from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict

from models.household import Household
from models.household_member import HouseholdMember
from repositories.base_repository import BaseRepository
from utils.helper import utc_now_iso

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.type_defs import (
        DeleteItemInputTableDeleteItemTypeDef,
        GetItemInputTableGetItemTypeDef,
        PutItemInputTablePutItemTypeDef,
    )


class HouseholdRepository(BaseRepository):
    def create_with_owner(self, household: Household, owner: HouseholdMember) -> None:
        pk = self.household_pk(household.id)
        self.dynamodb_service.put_new_transaction(
            [
                {"pk": pk, "sk": "META#HOUSEHOLD", **household.to_dynamo()},
                {"pk": pk, "sk": f"MEMBER#{owner.user_id}", **owner.to_dynamo()},
            ]
        )

    def get(self, household_id: str) -> Dict[str, Any] | None:
        get_params: GetItemInputTableGetItemTypeDef = {
            "Key": {"pk": f"HOUSEHOLD#{household_id}", "sk": "META#HOUSEHOLD"},
            "ConsistentRead": True,
        }
        return self.dynamodb_service.get(get_params)

    def update(self, household: Household) -> None:
        household.date_modified = utc_now_iso()
        put_params: PutItemInputTablePutItemTypeDef = {
            "ConditionExpression": "attribute_exists(pk)",
            "Item": {
                "pk": f"HOUSEHOLD#{household.id}",
                "sk": "META#HOUSEHOLD",
                **household.to_dynamo(),
            },
        }
        self.dynamodb_service.put(put_params)

    def delete(self, household_id: str) -> None:
        delete_params: DeleteItemInputTableDeleteItemTypeDef = {
            "Key": {"pk": f"HOUSEHOLD#{household_id}", "sk": "META#HOUSEHOLD"}
        }
        self.dynamodb_service.delete(delete_params)
