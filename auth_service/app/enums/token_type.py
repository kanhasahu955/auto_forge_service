"""Token type enum."""

from enum import Enum


class TokenType(str, Enum):
    """JWT token types."""

    ACCESS = "access"
    REFRESH = "refresh"
    VERIFICATION = "verification"
    RESET_PASSWORD = "reset_password"
