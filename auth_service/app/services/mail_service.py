"""Mailing service — OOP email sender using fastapi-mail."""

from typing import Any

from app.core.config import get_config


class MailService:
    """Async mail service — send transactional emails."""

    def __init__(self):
        self._config = get_config()
        self._connection: Any = None

    @property
    def is_enabled(self) -> bool:
        """Check if mail is configured and enabled."""
        return (
            self._config.mail_enabled
            and bool(self._config.mail_host)
            and bool(self._config.mail_username)
            and bool(self._config.mail_password)
        )

    async def send(
        self,
        to: str | list[str],
        subject: str,
        body: str,
        html: str | None = None,
    ) -> bool:
        """
        Send email. Returns True on success, False if disabled or on error.
        """
        if not self.is_enabled:
            return False

        try:
            from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

            cfg = self._config
            mail_conf = ConnectionConfig(
                MAIL_USERNAME=cfg.mail_username,
                MAIL_PASSWORD=cfg.mail_password,
                MAIL_FROM=cfg.mail_from,
                MAIL_FROM_NAME=cfg.mail_from_name,
                MAIL_PORT=cfg.mail_port,
                MAIL_SERVER=cfg.mail_host,
                MAIL_STARTTLS=not cfg.mail_use_ssl,
                MAIL_SSL_TLS=cfg.mail_use_ssl,
            )
            recipients = [to] if isinstance(to, str) else list(to)
            content = html if html else body
            subtype = MessageType.html if html else MessageType.plain
            message = MessageSchema(
                subject=subject,
                recipients=recipients,
                body=content,
                subtype=subtype,
            )
            fm = FastMail(mail_conf)
            await fm.send_message(message)
            return True
        except Exception:
            return False

    async def send_verification_email(self, to: str, name: str, verification_link: str) -> bool:
        """Send email verification link."""
        subject = "Verify your email"
        html = f"""
        <p>Hello {name},</p>
        <p>Please verify your email by clicking the link below:</p>
        <p><a href="{verification_link}">Verify Email</a></p>
        <p>If you did not request this, please ignore this email.</p>
        """
        return await self.send(to=to, subject=subject, body="", html=html)

    async def send_password_reset_email(self, to: str, name: str, reset_link: str) -> bool:
        """Send password reset link."""
        subject = "Reset your password"
        html = f"""
        <p>Hello {name},</p>
        <p>You requested a password reset. Click the link below:</p>
        <p><a href="{reset_link}">Reset Password</a></p>
        <p>If you did not request this, please ignore this email.</p>
        """
        return await self.send(to=to, subject=subject, body="", html=html)
