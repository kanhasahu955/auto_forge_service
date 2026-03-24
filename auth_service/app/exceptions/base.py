"""Base exception classes — OOP exception hierarchy."""

from typing import Any

from app.enums.error_code import ErrorCode
from app.common.schemas import ErrorDetail


class AppException(Exception):
    """Base application exception."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        code: ErrorCode = ErrorCode.INTERNAL_ERROR,
        details: list[ErrorDetail] | None = None,
        **kwargs: Any,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details or []
        self.extra = kwargs

    def to_error_response(self, trace_id: str | None = None) -> dict[str, Any]:
        """Convert to API error response dict."""
        return {
            "success": False,
            "message": self.message,
            "code": self.code.value,
            "details": [d.model_dump() for d in self.details] if self.details else None,
            "trace_id": trace_id,
        }
