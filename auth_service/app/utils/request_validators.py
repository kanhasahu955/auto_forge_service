"""Reusable Pydantic request validators — field and model validators."""

import re
from typing import Any

from pydantic import field_validator, model_validator

from app.constants.validation import MAX_EMAIL_LENGTH, MAX_NAME_LENGTH, MIN_NAME_LENGTH, MIN_PASSWORD_LENGTH


# Patterns for security checks
XSS_PATTERN = re.compile(r"[<>\"'`;]|javascript:|on\w+\s*=", re.I)
SQL_INJECTION_PATTERN = re.compile(r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|EXEC)\b|--|\;\s*$)", re.I)


def email_lower(v: str) -> str:
    """Normalize email to lowercase."""
    return v.lower().strip() if v else v


def no_xss(value: str) -> str:
    """Reject or sanitize potential XSS. Raises ValueError if unsafe."""
    if not value:
        return value
    if XSS_PATTERN.search(value):
        raise ValueError("Invalid characters in input")
    return value


def no_sql_injection(value: str) -> str:
    """Basic SQL injection check. Raises ValueError if suspicious."""
    if not value:
        return value
    if SQL_INJECTION_PATTERN.search(value):
        raise ValueError("Invalid input")
    return value


def name_sanitized(v: str) -> str:
    """Strip and validate name length."""
    s = v.strip()
    if len(s) < MIN_NAME_LENGTH:
        raise ValueError(f"Name must be at least {MIN_NAME_LENGTH} character(s)")
    if len(s) > MAX_NAME_LENGTH:
        raise ValueError(f"Name must be at most {MAX_NAME_LENGTH} characters")
    return s


def password_length(v: str) -> str:
    """Validate password length."""
    if len(v) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    return v


def email_normalized(v: str) -> str:
    """Normalize and truncate email."""
    s = v.lower().strip()[:MAX_EMAIL_LENGTH]
    if not s or "@" not in s:
        raise ValueError("Invalid email format")
    return s
