from typing import Any, Dict

from models.errors import AuthorizationError, NotFoundError
from models.household_member import HouseholdMember
from repositories.household_member_repository import HouseholdMemberRepository
from services.access_service import AccessService
from utils.helper import utc_now_iso


class HouseholdMemberService:
    def __init__(
        self,
        member_repository: HouseholdMemberRepository = None,
        access_service: AccessService = None,
    ):
        self.member_repository = member_repository or HouseholdMemberRepository()
        self.access = access_service or AccessService(
            member_repo=self.member_repository
        )

    def create(
        self, user_id: str, household_id: str, data: Dict[str, Any]
    ) -> HouseholdMember:
        actor_role, owner_id = self.access.require_member_manager(user_id, household_id)
        if (
            data["user_id"] == owner_id
            or data["role"] == "owner"
            or (actor_role == "admin" and data["role"] != "member")
        ):
            raise AuthorizationError("Cannot assign the requested household role")

        timestamp = utc_now_iso()
        member = HouseholdMember(
            household_id=household_id,
            date_created=timestamp,
            date_modified=timestamp,
            **data,
        )
        self.member_repository.create(member=member)
        return member

    def get_all(self, user_id: str, household_id: str) -> Dict[str, Any]:
        self.access.assert_household_member(user_id=user_id, household_id=household_id)
        response = self.member_repository.get_all(household_id=household_id)
        items = [HouseholdMember.from_dynamo(i) for i in response.get("items", [])]
        return {"items": items}

    def delete(self, user_id: str, household_id: str, member_user_id: str) -> None:
        actor_role, owner_id = self.access.require_member_manager(user_id, household_id)

        existing = self.member_repository.get(
            household_id=household_id, user_id=member_user_id
        )
        if not existing:
            raise NotFoundError(
                message="Member not found in household",
                resource_type="household_member",
                resource_id=member_user_id,
            )

        target_role = existing["role"]
        if (
            member_user_id == owner_id
            or target_role == "owner"
            or (actor_role == "admin" and target_role != "member")
        ):
            raise AuthorizationError("Cannot remove a member with this household role")

        self.member_repository.delete(household_id=household_id, user_id=member_user_id)
