from typing import Optional

from models.errors import NotFoundError
from models.user_profile import UserProfile
from repositories.user_profile_repository import UserProfileRepository
from utils.helper import utc_now_iso, validate_dict_str_value


class UserProfileService:
    def __init__(self, user_profile_repo: Optional[UserProfileRepository] = None):
        self.user_profile_repo = user_profile_repo or UserProfileRepository()

    def create(self, user_id: str, data: dict) -> UserProfile:
        now = utc_now_iso()
        user_profile = UserProfile(
            id=user_id, date_created=now, date_modified=now, **data
        )
        self.user_profile_repo.create(user_profile)
        return user_profile

    def get(self, user_id: str) -> UserProfile:
        item = self.user_profile_repo.get(user_id)
        if not item:
            raise NotFoundError("User profile not found", resource_type="user_profile")
        return UserProfile.from_dynamo(item)

    def update(self, user_id: str, data: dict) -> UserProfile:
        user_profile = self.get(user_id=user_id)

        user_profile.username = (
            validate_dict_str_value(data, "username", user_profile.username)
            or user_profile.username
        )
        user_profile.first_name = validate_dict_str_value(
            data, "first_name", user_profile.first_name
        )
        user_profile.last_name = validate_dict_str_value(
            data, "last_name", user_profile.last_name
        )

        self.user_profile_repo.update(user_profile=user_profile)

        return user_profile
