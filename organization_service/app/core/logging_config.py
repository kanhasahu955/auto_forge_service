"""Structured logging — structlog with config (log_level, log_json)."""

import logging
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import structlog

from app.core.config import get_config

IST = ZoneInfo("Asia/Kolkata")


def setup_logging() -> None:
    """Configure structlog from ORG_LOG_LEVEL and ORG_LOG_JSON."""
    cfg = get_config()
    level = getattr(logging, cfg.log_level.upper(), logging.INFO)

    root = logging.getLogger("organization_service")
    root.setLevel(level)
    if not root.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setLevel(level)
        handler.setFormatter(logging.Formatter("%(message)s"))
        root.addHandler(handler)
        root.propagate = False

    def ist_timestamper(logger, method_name, event_dict):
        dt = datetime.now(IST)
        event_dict["timestamp"] = dt.strftime("%I:%M:%S %p")
        return event_dict

    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        ist_timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    if cfg.log_json:
        processors = shared_processors + [
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ]
    else:
        processors = shared_processors + [structlog.dev.ConsoleRenderer(colors=True)]

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(level),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "organization_service"):
    return structlog.get_logger(name)
