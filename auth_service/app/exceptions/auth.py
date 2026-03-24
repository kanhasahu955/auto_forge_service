"""Auth-specific exceptions."""

from app.enums.error_code import ErrorCode
from app.exceptions.base import AppException
from app.constants.messages import (
    MSG_EMAIL_EXISTS,
    MSG_INVALID_CREDENTIALS,
    MSG_INVALID_TOKEN,
    MSG_NOT_AUTHENTICATED,
    MSG_USER_DEACTIVATED,
    MSG_USER_NOT_FOUND,
)


class AuthError(AppException):
    """Base auth error."""

    def __init__(self, message: str, status_code: int = 400, code: ErrorCode = ErrorCode.BAD_REQUEST, **kwargs):
        super().__init__(message, status_code=status_code, code=code, **kwargs)


class EmailAlreadyExistsError(AuthError):
    """Email already registered."""

    def __init__(self):
        super().__init__(MSG_EMAIL_EXISTS, status_code=409, code=ErrorCode.CONFLICT)


class InvalidCredentialsError(AuthError):
    """Invalid email or password."""

    def __init__(self):
        super().__init__(MSG_INVALID_CREDENTIALS, status_code=401, code=ErrorCode.UNAUTHORIZED)


class UserDeactivatedError(AuthError):
    """User account is deactivated."""

    def __init__(self):
        super().__init__(MSG_USER_DEACTIVATED, status_code=403, code=ErrorCode.FORBIDDEN)


class InvalidTokenError(AuthError):
    """Invalid or expired JWT."""

    def __init__(self):
        super().__init__(MSG_INVALID_TOKEN, status_code=401, code=ErrorCode.UNAUTHORIZED)


class NotAuthenticatedError(AuthError):
    """No valid auth credentials."""

    def __init__(self):
        super().__init__(MSG_NOT_AUTHENTICATED, status_code=401, code=ErrorCode.UNAUTHORIZED)


class UserNotFoundError(AuthError):
    """User not found."""

    def __init__(self):
        super().__init__(MSG_USER_NOT_FOUND, status_code=401, code=ErrorCode.UNAUTHORIZED)
