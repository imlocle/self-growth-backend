"""
Error handling utilities for consistent error responses across the application.
"""

import json
import logging
from functools import wraps
from typing import Any, Dict, Tuple

from models.errors import (
    AuthorizationError,
    BaseError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from utils.response_util import CORS_HEADERS

logger = logging.getLogger(__name__)


def handle_error(error: Exception) -> Tuple[int, str]:
    if isinstance(error, BaseError):
        if error.http_status >= 500:
            body = {"error": error.error_code, "message": "A service error occurred"}
        else:
            body = error.to_dict()
        return error.http_status, json.dumps(body)
    return 500, json.dumps(
        {
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
        }
    )


def create_error_response(status_code: int, error_body: str) -> Dict[str, Any]:
    """
    Create a standardized Lambda response for errors.

    Args:
        status_code: HTTP status code
        error_body: JSON string of error details

    Returns:
        Lambda response dictionary
    """
    return {
        "statusCode": status_code,
        "headers": {**CORS_HEADERS},
        "body": error_body,
    }


def error_response(error: Exception) -> Dict[str, Any]:
    """
    Convenience function to handle error and create Lambda response in one call.

    Args:
        error: The exception to handle
        include_traceback: Whether to include stack trace (dev only)

    Returns:
        Complete Lambda response dictionary
    """
    status_code, body = handle_error(error)
    return create_error_response(status_code, body)


# Specific error response helpers
def validation_error_response(
    message: str, field: str = None, value: Any = None
) -> Dict[str, Any]:
    """Create a validation error response"""
    error = ValidationError(message, field, value)
    return error_response(error)


def authorization_error_response(
    message: str = "Access denied", user_id: str = None
) -> Dict[str, Any]:
    """Create an authorization error response"""
    error = AuthorizationError(message, user_id)
    return error_response(error)


def not_found_error_response(
    message: str, resource_type: str = None, resource_id: str = None
) -> Dict[str, Any]:
    """Create a not found error response"""
    error = NotFoundError(message, resource_type, resource_id)
    return error_response(error)


def conflict_error_response(
    message: str, resource_type: str = None, conflict_field: str = None
) -> Dict[str, Any]:
    """Create a conflict error response"""
    error = ConflictError(message, resource_type, conflict_field=conflict_field)
    return error_response(error)


def handle_errors(operation: str):
    """Map exceptions at the Lambda entry point, including controller initialization."""

    def decorator(func):
        @wraps(func)
        def wrapper(event, context):
            try:
                return func(event, context)
            except Exception as error:
                request_id = getattr(context, "aws_request_id", None)
                log_error_with_context(
                    error, operation=operation, request_id=request_id
                )
                return error_response(error)

        return wrapper

    return decorator


def log_error_with_context(
    error: Exception,
    operation: str | None = None,
    request_id: str | None = None,
    **unused_context,
):
    if isinstance(error, BaseError) and error.http_status < 500:
        return

    logger.error(
        "Operation %s failed (%s), request_id=%s",
        operation,
        type(error).__name__,
        request_id if isinstance(request_id, str) else None,
    )
