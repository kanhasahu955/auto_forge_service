"""Exception handling middleware and handlers."""

import uuid
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from starlette.exceptions import HTTPException
from fastapi import FastAPI, Request, status

from app.core.logging_config import get_logger

logger = get_logger("auth_service.exception")
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.common.schemas import ErrorDetail
from app.enums.error_code import ErrorCode
from app.exceptions.base import AppException
from app.constants.messages import MSG_INTERNAL_ERROR, MSG_VALIDATION_ERROR


def _get_trace_id(request: Request) -> str:
    """Get or generate trace ID for request."""
    return getattr(request.state, "trace_id", None) or str(uuid.uuid4())


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handle AppException and subclasses."""
    trace_id = _get_trace_id(request)
    body = exc.to_error_response(trace_id=trace_id)
    return JSONResponse(status_code=exc.status_code, content=body)


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle Pydantic validation errors."""
    trace_id = _get_trace_id(request)
    details = [
        ErrorDetail(field=".".join(str(loc) for loc in err.get("loc", [])), message=err.get("msg", ""))
        for err in exc.errors()
    ]
    body = {
        "success": False,
        "message": MSG_VALIDATION_ERROR,
        "code": ErrorCode.VALIDATION_ERROR.value,
        "details": [d.model_dump() for d in details],
        "trace_id": trace_id,
    }
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=body)


async def http_exception_handler(request: Request, exc: "HTTPException") -> JSONResponse:
    """Handle Starlette/FastAPI HTTPException."""
    trace_id = _get_trace_id(request)
    detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    body = {
        "success": False,
        "message": detail,
        "code": "HTTP_ERROR",
        "details": None,
        "trace_id": trace_id,
    }
    return JSONResponse(status_code=exc.status_code, content=body)


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unhandled exceptions."""
    trace_id = _get_trace_id(request)
    logger.exception("unhandled_exception", error=str(exc), trace_id=trace_id)
    body = {
        "success": False,
        "message": MSG_INTERNAL_ERROR,
        "code": ErrorCode.INTERNAL_ERROR.value,
        "details": None,
        "trace_id": trace_id,
    }
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=body)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers."""
    from starlette.exceptions import HTTPException
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)
