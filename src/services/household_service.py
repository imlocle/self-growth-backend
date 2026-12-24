from typing import Any, Dict

from models.errors import AuthorizationError
from models.household import Household
from models.household_member import HouseholdMember
from repositories.household_repository import HouseholdRepository
from services.access_service import AccessService
from utils.helper import utc_now_iso, validate_dict_str_value


class HouseholdService:
    def __init__(
        self,
        household_repository: HouseholdRepository = None,
        access_service: AccessService = None,
    ):
        self.household_repository = household_repository or HouseholdRepository()
        self.access = access_service or AccessService(
            household_repo=self.household_repository
        )

    def create(
        self, user_id: str, household_id: str, data: Dict[str, Any]
    ) -> Household:
        timestamp = utc_now_iso()
        household = Household(
            id=household_id,
            owner_user_id=user_id,
            date_created=timestamp,
            date_modified=timestamp,
            **data,
        )
        owner = HouseholdMember(
            household_id=household_id,
            user_id=user_id,
            role="owner",
            date_created=timestamp,
            date_modified=timestamp,
        )
        self.household_repository.create_with_owner(household, owner)
        return household

    def get(self, user_id: str, household_id: str) -> Household:
        _, item = self.access.require_membership(user_id, household_id)
        return Household.from_dynamo(item)

    def get_all_for_user(self, user_id: str) -> Dict[str, Any]:
        memberships = self.access.member_repo.iter_for_user(user_id)
        households = []
        for membership in memberships:
            item = self.household_repository.get(membership["household_id"])
            if item:
                households.append(Household.from_dynamo(item))
        return {"items": households}

    def update(
        self, user_id: str, household_id: str, data: Dict[str, Any]
    ) -> Household:
        household = self.get(user_id=user_id, household_id=household_id)
        if household.owner_user_id != user_id:
            raise AuthorizationError(
                "Only the household owner can update the household"
            )
        household.name = validate_dict_str_value(data, "name", household.name)
        self.household_repository.update(household=household)
        return household

    def delete(self, user_id: str, household_id: str) -> None:
        household = self.get(user_id=user_id, household_id=household_id)
        if household.owner_user_id != user_id:
            raise AuthorizationError(
                "Only the household owner can delete the household"
            )
        self.household_repository.delete(household_id=household_id)
