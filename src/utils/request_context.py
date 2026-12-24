"""
Shared RequestContext for extracting and managing Lambda event context.
Used by both Handlers (for logging) and Controllers (for business logic).
"""

import base64
import binascii
import json
from collections.abc import Mapping
from typing import Any, Dict, Optional

from models.auth import AuthUser
from models.errors import AuthenticationError, ValidationError
from utils.helper import to_snake_case


class RequestContext:
    """
    Shared context object that extracts and caches all relevant data from Lambda events.

    Used by:
    - BaseHandler: For error logging context
    - BaseController: For request parsing and business logic

    Features:
    - Lazy loading: Data extracted only when accessed
    - Caching: Each property extracted once per request
    - Single source of truth: No duplicate extraction logic
    """

    def __init__(self, event: Dict[str, Any]):
        self.event = event

        # Caches for lazy-loaded properties
        self._claims_cache: Optional[Dict[str, Any]] = None
        self._path_params_cache: Optional[Dict[str, Any]] = None
        self._query_params_cache: Optional[Dict[str, Any]] = None
        self._body_cache: Optional[Dict[str, Any]] = None
        self._auth_user_cache: Optional[AuthUser] = None

    # =========================================================================
    # Core Properties (Lazy-loaded and cached)
    # =========================================================================

    @property
    def claims(self) -> Dict[str, Any]:
        """JWT claims from the authorizer"""
        if self._claims_cache is None:
            context = self.event
            for key in ("requestContext", "authorizer", "jwt", "claims"):
                context = context.get(key) if isinstance(context, Mapping) else None
            self._claims_cache = dict(context) if isinstance(context, Mapping) else {}
        return self._claims_cache

    @property
    def path_params(self) -> Dict[str, Any]:
        """Path parameters (raw, camelCase keys)"""
        if self._path_params_cache is None:
            self._path_params_cache = self.event.get("pathParameters") or {}
        return self._path_params_cache

    @property
    def query_params(self) -> Dict[str, Any]:
        """Query string parameters"""
        if self._query_params_cache is None:
            self._query_params_cache = self.event.get("queryStringParameters") or {}
        return self._query_params_cache

    @property
    def body(self) -> Dict[str, Any]:
        """Parsed request body with snake_case keys"""
        if self._body_cache is None:
            raw_body = self.event.get("body")
            if raw_body is None or raw_body == "":
                self._body_cache = {}
                return self._body_cache
            try:
                if self.event.get("isBase64Encoded"):
                    raw_body = base64.b64decode(raw_body, validate=True)
                parsed = json.loads(raw_body)
            except (ValueError, TypeError, binascii.Error) as error:
                raise ValidationError(
                    "Request body must be valid JSON", field="body"
                ) from error
            if not isinstance(parsed, dict):
                raise ValidationError(
                    "Request body must be a JSON object", field="body"
                )
            normalized = {to_snake_case(key): value for key, value in parsed.items()}
            if len(normalized) != len(parsed):
                raise ValidationError(
                    "Request body contains ambiguous field names", field="body"
                )
            self._body_cache = normalized
        return self._body_cache

    @property
    def raw_body(self) -> Optional[str]:
        """Raw request body string"""
        return self.event.get("body")

    @property
    def auth_user(self) -> Optional[AuthUser]:
        """Authenticated user from JWT claims"""
        if self._auth_user_cache is None:
            self._auth_user_cache = AuthUser.from_claims(self.claims)
        return self._auth_user_cache

    # =========================================================================
    # Convenience Properties (Derived from core properties)
    # =========================================================================

    @property
    def user_id(self) -> Optional[str]:
        """User ID from JWT claims"""
        return self.auth_user.user_id if self.auth_user else None

    @property
    def email(self) -> Optional[str]:
        """Email from JWT claims"""
        return self.auth_user.email if self.auth_user else None

    @property
    def household_id(self) -> Optional[str]:
        """Household ID from path parameters"""
        return self.path_params.get("householdId")

    @property
    def subject_id(self) -> Optional[str]:
        """Subject ID from path parameters"""
        return self.path_params.get("subjectId")

    @property
    def todo_id(self) -> Optional[str]:
        """Todo ID from path parameters"""
        return self.path_params.get("todoId")

    @property
    def habit_id(self) -> Optional[str]:
        """Habit ID from path parameters"""
        return self.path_params.get("habitId")

    @property
    def request_id(self) -> Optional[str]:
        """AWS request ID"""
        context = self.event.get("requestContext")
        return context.get("requestId") if isinstance(context, Mapping) else None

    @property
    def http_method(self) -> Optional[str]:
        """HTTP method (GET, POST, etc.)"""
        return self.event.get("httpMethod") or self.event.get("requestContext", {}).get(
            "http", {}
        ).get("method")

    @property
    def path(self) -> Optional[str]:
        """Request path"""
        return self.event.get("requestContext", {}).get("path") or self.event.get(
            "rawPath"
        )

    # =========================================================================
    # Utility Methods
    # =========================================================================

    def get_path_param(self, key: str, required: bool = False) -> Optional[str]:
        """
        Get a path parameter by key (camelCase).

        Args:
            key: Parameter key (e.g., 'householdId')
            required: If True, raises error when missing

        Returns:
            Parameter value or None

        Raises:
            ValidationError: If required and missing
        """
        value = self.path_params.get(key)
        if required and not value:
            raise ValidationError(f"Missing required path parameter: {key}", field=key)
        return value

    def get_query_param(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a query parameter by key with optional default"""
        return self.query_params.get(key, default)

    def get_body_field(self, key: str, default: Any = None) -> Any:
        """Get a field from the parsed body (snake_case key)"""
        return self.body.get(key, default)

    def require_auth(self) -> AuthUser:
        """
        Require authenticated user.

        Returns:
            AuthUser object

        Raises:
            AuthenticationError: If no authenticated user
        """
        if not self.auth_user:
            raise AuthenticationError("Authentication required")
        return self.auth_user

    def require_household_id(self) -> str:
        """
        Require household ID from path parameters.

        Returns:
            Household ID

        Raises:
            ValidationError: If missing
        """
        if not self.household_id:
            raise ValidationError(
                "Missing required path parameter: householdId", field="householdId"
            )
        return self.household_id

    def require_subject_id(self) -> str:
        """
        Require subject ID from path parameters.

        Returns:
            Subject ID

        Raises:
            ValidationError: If missing
        """
        if not self.subject_id:
            raise ValidationError(
                "Missing required path parameter: subjectId", field="subjectId"
            )
        return self.subject_id

    def require_todo_id(self) -> str:
        """
        Require todo ID from path parameters.

        Returns:
            Todo ID

        Raises:
            ValidationError: If missing
        """
        if not self.todo_id:
            raise ValidationError(
                "Missing required path parameter: todoId", field="todoId"
            )
        return self.todo_id

    def require_habit_id(self) -> str:
        """
        Require habit ID from path parameters.

        Returns:
            Habit ID

        Raises:
            ValidationError: If missing
        """
        if not self.habit_id:
            raise ValidationError(
                "Missing required path parameter: habitId", field="habitId"
            )
        return self.habit_id


def create_request_context(event: Dict[str, Any]) -> RequestContext:
    """Factory function to create RequestContext from Lambda event"""
    return RequestContext(event)
