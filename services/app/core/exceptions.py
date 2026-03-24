"""Application exceptions."""
from fastapi import HTTPException


class AppError(HTTPException):
    """Base application error."""

    def __init__(self, status_code: int = 500, detail: str = "Internal error") -> None:
        super().__init__(status_code=status_code, detail=detail)


class NotFoundError(AppError):
    """Resource not found."""

    def __init__(self, detail: str = "Not found") -> None:
        super().__init__(status_code=404, detail=detail)


class UnauthorizedError(AppError):
    """Authentication required or invalid."""

    def __init__(self, detail: str = "Unauthorized") -> None:
        super().__init__(status_code=401, detail=detail)


class ForbiddenError(AppError):
    """Access forbidden."""

    def __init__(self, detail: str = "Forbidden") -> None:
        super().__init__(status_code=403, detail=detail)


class ValidationError(AppError):
    """Request validation failed."""

    def __init__(self, detail: str = "Validation error") -> None:
        super().__init__(status_code=422, detail=detail)
