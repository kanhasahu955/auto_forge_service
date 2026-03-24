"""Common API response schemas — success/error wrappers."""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

from app.enums.error_code import ErrorCode


T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standard success response wrapper."""

    success: bool = True
    data: T
    message: str | None = None


class ErrorDetail(BaseModel):
    """Error detail for validation or field errors."""

    field: str | None = None
    message: str
    code: ErrorCode | str | None = None


class ErrorResponse(BaseModel):
    """Standard error response schema."""

    success: bool = False
    message: str
    code: ErrorCode = ErrorCode.BAD_REQUEST
    details: list[ErrorDetail] | None = None
    trace_id: str | None = None


# Re-export for convenience
__all__ = ["ApiResponse", "ErrorResponse", "ErrorDetail"]
