"""Colored structured logging — dev (colored) and prod (JSON)."""
from __future__ import annotations

import logging
import logging.config
import sys
from datetime import datetime
from typing import Any

import structlog
from structlog.types import Processor


class _ColoredRenderer:
    """Colored console renderer for development."""

    _R = "\033[0m"
    _B = "\033[1m"
    _DIM = "\033[2m"
    _LV: dict[str, tuple[str, str]] = {
        "debug": ("DEBUG", "\033[0;37m"),
        "info": ("INFO ", "\033[1;32m"),
        "warning": ("WARN ", "\033[1;33m"),
        "error": ("ERROR", "\033[1;31m"),
        "critical": ("CRIT ", "\033[1;35;41m"),
    }
    _KC = "\033[2;37m"
    _VC = "\033[0;33m"
    _LC = "\033[0;34m"
    _MC: dict[str, str] = {
        "GET": "\033[1;36m",
        "POST": "\033[1;32m",
        "PUT": "\033[1;33m",
        "PATCH": "\033[1;34m",
        "DELETE": "\033[1;31m",
    }
    _SC: dict[int, str] = {2: "\033[1;32m", 3: "\033[1;36m", 4: "\033[1;33m", 5: "\033[1;31m"}
    _ST: dict[int, str] = {
        200: "OK",
        201: "Created",
        204: "No Content",
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found",
        422: "Unprocessable",
        500: "Internal Error",
    }

    def _fmt_ts(self, raw: str) -> str:
        try:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            return dt.strftime("%H:%M:%S") + f".{dt.microsecond // 1000:03d}"
        except Exception:
            return (raw[:12] + "…") if len(raw) > 12 else raw.ljust(12)

    def __call__(self, _logger: Any, _method: str, event_dict: dict[str, Any]) -> str:
        ts = self._fmt_ts(event_dict.pop("timestamp", ""))
        level = event_dict.pop("level", "info").lower()
        event = str(event_dict.pop("event", ""))
        name = event_dict.pop("logger", "")
        exc = event_dict.pop("exception", None)

        label, lc = self._LV.get(level, (level.upper()[:5].ljust(5), ""))
        dim_ts = f"{self._DIM}{ts}{self._R}"
        lvl_str = f"{lc}{label}{self._R}"
        ln_str = f"  {self._DIM}[{self._LC}{name}{self._R}{self._DIM}]{self._R}" if name else ""

        if event == "request":
            method = str(event_dict.pop("method", ""))
            path = str(event_dict.pop("path", ""))
            status = int(event_dict.pop("status", 0))
            dur = event_dict.pop("duration_ms", "?")
            client = event_dict.pop("client", "-")
            mc = self._MC.get(method, "")
            sc = self._SC.get(status // 100, "")
            st = self._ST.get(status, "")
            return (
                f"{dim_ts}  {lvl_str}  {sc}→{self._R} {mc}{method:<7}{self._R}"
                f" {self._B}{path:<45}{self._R}  {sc}{status} {st}{self._R}"
                f"  {self._DIM}{dur}ms{self._R}  {self._DIM}{client}{self._R}"
            )

        kv = (
            "  "
            + "  ".join(f"{self._KC}{k}{self._R}={self._VC}{v}{self._R}" for k, v in event_dict.items())
            if event_dict
            else ""
        )
        line = f"{dim_ts}  {lvl_str}  {self._B}{event:<40}{self._R}{kv}{ln_str}"

        if exc:
            indented = "\n".join(f"    {l}" for l in str(exc).rstrip().splitlines())
            line += f"\n\033[0;31m{indented}{self._R}"
        return line


def configure_logging(
    log_level: str = "INFO",
    use_json: bool = False,
) -> None:
    """Configure structlog and stdlib logging."""
    level = getattr(logging, log_level.upper(), logging.INFO)
    timestamper = structlog.processors.TimeStamper(fmt="iso", utc=True)
    shared: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.PositionalArgumentsFormatter(),
        timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    renderer: Any = structlog.processors.JSONRenderer() if use_json else _ColoredRenderer()

    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "structlog": {
                    "()": structlog.stdlib.ProcessorFormatter,
                    "processors": [
                        structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                        renderer,
                    ],
                    "foreign_pre_chain": shared,
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "structlog",
                    "stream": sys.stdout,
                }
            },
            "root": {"level": log_level.upper(), "handlers": ["console"]},
            "loggers": {
                "uvicorn": {"handlers": ["console"], "propagate": False, "level": "INFO"},
                "uvicorn.error": {"handlers": ["console"], "propagate": False, "level": "INFO"},
                "uvicorn.access": {"handlers": ["console"], "propagate": False, "level": "WARNING"},
                "websockets": {"handlers": ["console"], "propagate": False, "level": "WARNING"},
            },
        }
    )
    structlog.configure(
        processors=shared + [structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.BoundLogger:
    """Get a bound structlog logger."""
    return structlog.get_logger(name)
