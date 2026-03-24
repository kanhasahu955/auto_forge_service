"""Token generation for invitations."""

import secrets


def generate_invitation_token() -> str:
    """Generate secure URL-safe token for invitation links."""
    return secrets.token_urlsafe(32)
