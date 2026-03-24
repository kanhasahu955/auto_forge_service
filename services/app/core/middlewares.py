"""Custom middlewares — request logging, timing, request ID."""
import time
import uuid
from typing import Callable

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.config import get_config
from app.core.logging import get_logger

log = get_logger("middleware")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log each request with method, path, status, duration, client."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start = time.perf_counter()
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())[:8]
        if get_config().log_request_id:
            structlog.contextvars.bind_contextvars(request_id=request_id)
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        client = request.client.host if request.client else "-"
        log.info(
            "request",
            method=request.method,
            path=request.url.path,
            status=response.status_code,
            duration_ms=f"{duration_ms:.1f}",
            client=client,
        )
        response.headers["x-request-id"] = request_id
        return response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Add x-request-id to context for all requests."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        structlog.contextvars.bind_contextvars(request_id=request_id)
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response
