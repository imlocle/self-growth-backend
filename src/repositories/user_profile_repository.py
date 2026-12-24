from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict

from models.user_profile import UserProfile
from repositories.base_repository import BaseRepository
from utils.helper import utc_now_iso

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.type_defs import (
        GetItemInputTableGetItemTypeDef,
        PutItemInputTablePutItemTypeDef,
    )


class UserProfileRepository(BaseRepository):
    def create(self, user_profile: UserProfile) -> None:
        self.dynamodb_service.put_new(
            {
                "pk": f"AUTHUSER#{user_profile.id}",
                "sk": "META#PROFILE",
                **user_profile.to_dynamo(),
            },
            "User already has a profile",
        )

    def get(self, user_id: str) -> Dict[str, Any] | None:
        get_params: GetItemInputTableGetItemTypeDef = {
            "Key": {"pk": f"AUTHUSER#{user_id}", "sk": "META#PROFILE"},
            "ConsistentRead": True,
        }
        return self.dynamodb_service.get(get_params)

    def update(self, user_profile: UserProfile) -> None:
        user_profile.date_modified = utc_now_iso()
        put_params: PutItemInputTablePutItemTypeDef = {
            "Item": {
                "pk": f"AUTHUSER#{user_profile.id}",
                "sk": "META#PROFILE",
                **user_profile.to_dynamo(),
            }
        }
        self.dynamodb_service.put(put_params)
