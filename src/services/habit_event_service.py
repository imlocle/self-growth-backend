from datetime import datetime, timezone

from models.enum import HabitCounterEnum, HabitStatusEnum
from models.errors import NotFoundError
from models.habit_event import HabitEvent
from repositories.habit_event_repository import HabitEventRepository
from repositories.habit_repository import HabitRepository
from services.access_service import AccessService
from utils.helper import generate_id, habit_period_key, utc_now_iso


class HabitEventService:
    def __init__(
        self,
        event_repo: HabitEventRepository | None = None,
        habit_repo: HabitRepository | None = None,
        access_service: AccessService | None = None,
    ):
        self.event_repo = event_repo or HabitEventRepository()
        self.habit_repo = habit_repo or HabitRepository()
        self.access = access_service or AccessService()

    def create(
        self,
        user_id: str,
        household_id: str,
        subject_id: str,
        habit_id: str,
        data: dict,
    ) -> HabitEvent:
        self.access.assert_household_member(user_id=user_id, household_id=household_id)
        self.access.assert_subject_in_household(
            household_id=household_id, subject_id=subject_id
        )

        habit_item = self.habit_repo.get(
            household_id=household_id, subject_id=subject_id, habit_id=habit_id
        )
        if not habit_item or habit_item.get("status") == HabitStatusEnum.DELETED:
            raise NotFoundError("Habit not found")

        counter = HabitCounterEnum(
            habit_item.get("counter", HabitCounterEnum.DAILY.value)
        )
        period_key = habit_period_key(counter, datetime.now(timezone.utc))

        now = utc_now_iso()
        event = HabitEvent(
            id=generate_id(),
            household_id=household_id,
            subject_id=subject_id,
            habit_id=habit_id,
            period_key=period_key,
            date_created=now,
            date_modified=now,
            **data,
        )

        self.event_repo.create(event)
        return event

    def get(
        self,
        user_id: str,
        household_id: str,
        subject_id: str,
        habit_id: str,
        period_key: str,
    ) -> HabitEvent:
        """Get a single habit event by period key."""
        self.access.assert_household_member(user_id=user_id, household_id=household_id)
        self.access.assert_subject_in_household(
            household_id=household_id, subject_id=subject_id
        )

        item = self.event_repo.get(
            household_id=household_id,
            subject_id=subject_id,
            habit_id=habit_id,
            period_key=period_key,
        )
        if not item:
            raise NotFoundError(
                message="Habit event not found",
                resource_type="habit_event",
                resource_id=f"{habit_id}:{period_key}",
            )
        return HabitEvent.from_dynamo(item)

    def get_all(
        self,
        user_id: str,
        household_id: str,
        subject_id: str,
        habit_id: str,
        limit: int | None = None,
        next_token: dict | None = None,
        status: str | None = None,
    ) -> dict:
        """Get all habit events for a habit."""
        self.access.assert_household_member(user_id=user_id, household_id=household_id)
        self.access.assert_subject_in_household(
            household_id=household_id, subject_id=subject_id
        )

        if not self.habit_repo.get(
            household_id=household_id, subject_id=subject_id, habit_id=habit_id
        ):
            raise NotFoundError("Habit not found", resource_type="habit")

        filter_expr = None
        expr_names = None
        expr_values = None
        if status:
            filter_expr = "#status = :status"
            expr_names = {"#status": "status"}
            expr_values = {":status": status}

        response = self.event_repo.get_all(
            household_id=household_id,
            subject_id=subject_id,
            habit_id=habit_id,
            limit=limit,
            next_token=next_token,
            filter_expression=filter_expr,
            expression_attr_names=expr_names,
            expression_attr_values=expr_values,
        )
        items = [HabitEvent.from_dynamo(i) for i in response.get("items", [])]
        return {
            "items": items,
            "lastEvaluatedKey": response.get("lastEvaluatedKey"),
        }
