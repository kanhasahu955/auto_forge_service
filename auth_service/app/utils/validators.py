"""Reusable validators."""

from app.constants.validation import MAX_EMAIL_LENGTH, MAX_NAME_LENGTH, MIN_NAME_LENGTH


def validate_name(name: str) -> tuple[bool, str | None]:
    """Validate name length. Returns (is_valid, error_message)."""
    stripped = name.strip()
    if len(stripped) < MIN_NAME_LENGTH:
        return False, f"Name must be at least {MIN_NAME_LENGTH} character(s)"
    if len(stripped) > MAX_NAME_LENGTH:
        return False, f"Name must be at most {MAX_NAME_LENGTH} characters"
    return True, None


def sanitize_string(value: str, max_len: int = MAX_EMAIL_LENGTH) -> str:
    """Strip whitespace and truncate."""
    return value.strip()[:max_len]
