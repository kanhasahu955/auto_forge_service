"""Email service with template support."""
from pathlib import Path
from typing import Any

from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import get_config
from app.core.logging import get_logger

log = get_logger("email")

_fastmail: FastMail | None = None
_jinja_env: Environment | None = None


def _get_templates_dir() -> Path:
    """Resolve email templates directory."""
    cfg = get_config()
    path = Path(cfg.mail_templates_dir)
    if not path.is_absolute():
        # Relative to app package
        base = Path(__file__).resolve().parent.parent.parent
        path = base / path
    return path


def init_email() -> None:
    """Initialize FastMail and Jinja environment."""
    global _fastmail, _jinja_env
    cfg = get_config()
    if not cfg.mail_enabled:
        log.info("mail_disabled", reason="API_MAIL_ENABLED=false")
        return
    templates_dir = _get_templates_dir()
    templates_dir.mkdir(parents=True, exist_ok=True)
    _fastmail = FastMail(
        ConnectionConfig(
            MAIL_USERNAME=cfg.mail_username,
            MAIL_PASSWORD=cfg.mail_password,
            MAIL_FROM=cfg.mail_from_email,
            MAIL_FROM_NAME=cfg.mail_from_name,
            MAIL_PORT=cfg.mail_port,
            MAIL_SERVER=cfg.mail_host,
            MAIL_STARTTLS=cfg.mail_use_tls,
            MAIL_SSL_TLS=cfg.mail_use_ssl,
            USE_CREDENTIALS=bool(cfg.mail_username and cfg.mail_password),
        )
    )
    _jinja_env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(["html", "xml"]),
        auto_reload=cfg.is_development,
    )
    log.info("email_initialized", templates_dir=str(templates_dir))


def render_template(template_name: str, **context: Any) -> str:
    """Render an email template with Jinja2."""
    if _jinja_env is None:
        init_email()
    if _jinja_env is None:
        raise RuntimeError("Email templates not available")
    tpl = _jinja_env.get_template(template_name)
    return tpl.render(**context)


async def send_email(
    to: str | list[str],
    subject: str,
    body_html: str,
    body_text: str | None = None,
) -> bool:
    """Send an email. Returns False if mail is disabled."""
    cfg = get_config()
    if not cfg.mail_enabled or _fastmail is None:
        log.debug("mail_skipped", to=to, subject=subject, reason="disabled")
        return False
    recipients = [to] if isinstance(to, str) else to
    msg = MessageSchema(
        subject=subject,
        recipients=recipients,
        body=body_html,
        subtype=MessageType.html,
    )
    await _fastmail.send_message(msg)
    log.info("mail_sent", to=recipients, subject=subject)
    return True


async def send_templated_email(
    to: str | list[str],
    subject: str,
    template_name: str,
    **context: Any,
) -> bool:
    """Send email from a Jinja2 template."""
    body_html = render_template(template_name, **context)
    return await send_email(to, subject, body_html)
