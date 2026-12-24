import re
import uuid
from datetime import datetime, timezone
from typing import Any

from models.enum import HabitCounterEnum
from models.errors import ValidationError


def generate_id() -> str:
    return uuid.uuid4().hex


def utc_now_iso() -> str:
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def parse_iso(dt_str: str | None):
    if not dt_str:
        return datetime.min.replace(tzinfo=timezone.utc)
    # assuming timestamps look like "2025-01-01T10:00:00Z"
    if dt_str.endswith("Z"):
        dt_str = dt_str.replace("Z", "+00:00")
    value = datetime.fromisoformat(dt_str)
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def to_camel_case(s: str) -> str:
    """
    Convert snake_case or kebab-case to camelCase.
    """
    words = to_snake_case(s).replace("-", "_").split("_")
    s = words[0] + "".join(word.capitalize() for word in words[1:])
    return s[0].lower() + s[1:] if s else s


def dict_keys_to_camel_case(obj: Any):
    """
    Recursively convert all dict keys to camelCase.
    Handles:
    - dict
    - list
    - primitives
    """
    if isinstance(obj, dict):
        new_dict = {}
        for key, value in obj.items():
            new_key = to_camel_case(key)
            new_dict[new_key] = dict_keys_to_camel_case(value)
        return new_dict

    elif isinstance(obj, list):
        return [dict_keys_to_camel_case(item) for item in obj]

    else:
        return obj


def to_snake_case(s: str) -> str:
    """
    Convert camelCase or PascalCase into snake_case.
    Handles transitions like:
    - userId -> user_id
    - UserID -> user_id
    - dateCreated -> date_created
    """
    s = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", s)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return s.lower()


def dict_keys_to_snake_case(obj: Any):
    """
    Recursively convert dictionary keys from camelCase to snake_case.
    Handles:
    - dict
    - list
    - primitives
    """
    if isinstance(obj, dict):
        new_dict = {}
        for key, value in obj.items():
            new_key = to_snake_case(key)
            new_dict[new_key] = dict_keys_to_snake_case(value)
        return new_dict

    elif isinstance(obj, list):
        return [dict_keys_to_snake_case(item) for item in obj]

    else:
        return obj


def parse_enum(enum_class: Any, raw_value: str):
    """
    Universal helper to validate and parse enums across the app.

    Args:
        enum_class: The Enum class to validate against.
        raw_value: The incoming value from input (string/int/etc.).

    Returns:
        An enum instance.

    Raises:
        ValueError: If the value is not valid for the given enum.
    """
    try:
        return enum_class(raw_value)
    except ValueError:
        allowed = [e.value for e in enum_class]
        raise ValueError(f"Invalid value: '{raw_value}'. Allowed values: {allowed}")


def validate_dict_str_value(
    data: dict, key: str, default: str | None = None
) -> str | None:
    if key in data:
        value = data[key]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} must be a non-empty string")
        return value
    return default


def encode_next_token(last_evaluated_key: dict | None) -> str | None:
    """Encode DynamoDB LastEvaluatedKey as a base64 token for the client."""
    if not last_evaluated_key:
        return None
    import base64
    import json

    return base64.urlsafe_b64encode(json.dumps(last_evaluated_key).encode()).decode()


def decode_next_token(token: str | None) -> dict | None:
    """Decode a base64 pagination token back to DynamoDB ExclusiveStartKey."""
    if not token:
        return None
    import base64
    import json

    try:
        decoded = json.loads(base64.b64decode(token, altchars=b"-_", validate=True))
    except (ValueError, TypeError) as error:
        raise ValidationError("Invalid pagination token", field="nextToken") from error
    if (
        not isinstance(decoded, dict)
        or decoded.keys() != {"pk", "sk"}
        or any(not isinstance(value, str) or not value for value in decoded.values())
    ):
        raise ValidationError("Invalid pagination token", field="nextToken")
    return decoded


def habit_period_key(counter: HabitCounterEnum, when: datetime) -> str:
    """Get the UTC calendar period for a habit event."""
    utc = when.astimezone(timezone.utc)
    if counter == HabitCounterEnum.WEEKLY:
        year, week, _ = utc.isocalendar()
        return f"{year:04d}-W{week:02d}"
    if counter == HabitCounterEnum.MONTHLY:
        return f"{utc.year:04d}-{utc.month:02d}"
    return utc.date().isoformat()
