from collections.abc import Callable
from typing import Any

from utils.error_handler import handle_errors
from utils.request_context import RequestContext


class BaseHandler:
    """Build a request context shared with the controller."""

    def __init__(self, event: dict[str, Any]):
        self.event = event
        self.request_context = RequestContext(event)


def lambda_handler_with_errors(operation_name: str) -> Callable:
    return handle_errors(operation_name)
