"""Shared utilities."""
import hashlib
import re
import secrets
from datetime import datetime, timezone
from typing import TypeVar
from uuid import UUID

T = TypeVar("T")


def generate_token(length: int = 32) -> str:
    """Generate a cryptographically secure random token."""
    return secrets.token_urlsafe(length)


def generate_slug(text: str, max_length: int = 80) -> str:
    """Convert text to URL-friendly slug."""
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[-\s]+", "-", slug).strip("-")
    return slug[:max_length] if len(slug) > max_length else slug


def hash_sha256(value: str) -> str:
    """SHA-256 hash of a string."""
    return hashlib.sha256(value.encode()).hexdigest()


def utc_now() -> datetime:
    """Current UTC datetime."""
    return datetime.now(timezone.utc)


def is_valid_uuid(value: str) -> bool:
    """Check if string is a valid UUID."""
    try:
        UUID(value)
        return True
    except (ValueError, TypeError):
        return False


def coalesce(*values: T | None) -> T | None:
    """Return first non-None value."""
    for v in values:
        if v is not None:
            return v
    return None
