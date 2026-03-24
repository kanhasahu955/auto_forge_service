"""Custom exception hierarchy and error handling."""

from app.exceptions.base import AppException
from app.exceptions.auth import AuthError

__all__ = ["AppException", "AuthError"]
