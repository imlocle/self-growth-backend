from typing import Any

from models.errors import (
    AuthorizationError,
    HouseholdMembershipError,
    NotFoundError,
    SubjectNotFoundError,
)
from repositories.household_member_repository import HouseholdMemberRepository
from repositories.household_repository import HouseholdRepository
from repositories.household_subject_repository import HouseholdSubjectRepository


class AccessService:
    def __init__(
        self,
        member_repo: HouseholdMemberRepository | None = None,
        subject_repo: HouseholdSubjectRepository | None = None,
        household_repo: HouseholdRepository | None = None,
    ):
        self.member_repo = member_repo or HouseholdMemberRepository()
        self.subject_repo = subject_repo or HouseholdSubjectRepository()
        self.household_repo = household_repo or HouseholdRepository()

    def require_membership(
        self, user_id: str, household_id: str
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        member = self.member_repo.get(household_id=household_id, user_id=user_id)
        if not member:
            raise HouseholdMembershipError(user_id, household_id)

        # Parent deletion revokes access to retained child records.
        household = self.household_repo.get(household_id)
        if not household:
            raise NotFoundError("Household not found", resource_type="household")
        return member, household

    def assert_household_member(self, user_id: str, household_id: str) -> None:
        self.require_membership(user_id, household_id)

    def require_member_manager(
        self, user_id: str, household_id: str
    ) -> tuple[str, str]:
        member, household = self.require_membership(user_id, household_id)
        owner = household["owner_user_id"]
        if owner == user_id:
            return "owner", owner
        if member["role"] == "admin":
            return "admin", owner
        raise AuthorizationError(
            "Household membership management requires an owner or admin"
        )

    def assert_subject_in_household(self, household_id: str, subject_id: str) -> None:
        subject = self.subject_repo.get(
            household_id=household_id, subject_id=subject_id
        )
        if not subject:
            raise SubjectNotFoundError(subject_id, household_id)
