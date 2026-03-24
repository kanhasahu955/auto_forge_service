"""Trace ID middleware — add unique trace_id to each request."""

import uuid

import structlog.contextvars
from starlette.requests import Request


async def trace_id_middleware(request: Request, call_next):
    """Add trace_id to request.state and structlog context for correlation."""
    trace_id = request.headers.get("X-Trace-ID") or str(uuid.uuid4())
    request.state.trace_id = trace_id
    structlog.contextvars.bind_contextvars(trace_id=trace_id)
    try:
        response = await call_next(request)
        response.headers["X-Trace-ID"] = trace_id
        return response
    finally:
        structlog.contextvars.clear_contextvars()
