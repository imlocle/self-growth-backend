from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from models.base_model import BaseModel
from models.enum import (
    DifficultyEnum,
    HabitCounterEnum,
    HabitStatusEnum,
    HabitTypeEnum,
)
from models.errors import MissingRequiredFieldError
from utils.validation import validate_habit_data


@dataclass
class Habit(BaseModel):
    id: str
    title: str
    household_id: str
    subject_id: str
    date_created: str
    date_modified: str

    counter: HabitCounterEnum = HabitCounterEnum.DAILY
    entity: str = "Habit"
    description: Optional[str] = None
    difficulty: DifficultyEnum = DifficultyEnum.EASY
    status: HabitStatusEnum = HabitStatusEnum.ACTIVE
    type: HabitTypeEnum = HabitTypeEnum.BUILD

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and normalize incoming habit data.
        Returns a dict with parsed fields.
        Service assigns id + timestamps.
        """

        if "title" not in data:
            raise MissingRequiredFieldError("title")
        data = validate_habit_data(data)
        title = data["title"]

        counter: HabitCounterEnum = HabitCounterEnum(
            data.get("counter", HabitCounterEnum.DAILY.value)
        )

        description = data.get("description")

        difficulty: DifficultyEnum = DifficultyEnum(
            data.get("difficulty", DifficultyEnum.EASY.value)
        )
        habit_type: HabitTypeEnum = HabitTypeEnum(
            data.get("type", HabitTypeEnum.BUILD.value)
        )
        status: HabitStatusEnum = HabitStatusEnum(
            data.get("status", HabitStatusEnum.ACTIVE.value)
        )

        return {
            "title": title.strip(),
            "counter": counter,
            "description": description,
            "difficulty": difficulty,
            "type": habit_type,
            "status": status,
        }

    @classmethod
    def from_dynamo(cls, item: Dict[str, Any]) -> "Habit":
        """
        Convert a DynamoDB item to a Habit instance.
        """
        return cls(
            id=item["id"],
            household_id=item["household_id"],
            subject_id=item["subject_id"],
            title=item["title"],
            description=item.get("description"),
            counter=HabitCounterEnum(item.get("counter", HabitCounterEnum.DAILY.value)),
            difficulty=DifficultyEnum(
                item.get("difficulty", DifficultyEnum.EASY.value)
            ),
            entity=item.get("entity", "Habit"),
            type=HabitTypeEnum(item["type"]),
            status=HabitStatusEnum(item["status"]),
            date_created=item["date_created"],
            date_modified=item["date_modified"],
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "entity": self.entity,
            "household_id": self.household_id,
            "subject_id": self.subject_id,
            "title": self.title,
            "description": self.description,
            "counter": self.counter.value,
            "difficulty": self.difficulty.value,
            "status": self.status.value,
            "type": self.type.value,
            "date_created": self.date_created,
            "date_modified": self.date_modified,
        }
