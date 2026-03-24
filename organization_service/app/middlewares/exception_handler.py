"""Exception handlers — validation, HTTP, database, generic."""
import uuid

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.database_exceptions import build_error_response, format_database_error
from app.core.logging_config import get_logger

logger = get_logger("organization_service.exception")


def _get_trace_id(request: Request) -> str:
    return getattr(request.state, "trace_id", None) or str(uuid.uuid4())


async def database_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """Format SQLAlchemy/database errors with user-friendly messages and fix hints."""
    trace_id = _get_trace_id(request)
    info = format_database_error(exc)
    logger.warning(
        "database_error",
        code=info.code,
        message=info.message,
        trace_id=trace_id,
        raw_error=info.raw_error[:500] if info.raw_error else None,
    )
    body = build_error_response(info, trace_id=trace_id)
    return JSONResponse(status_code=info.http_status, content=body)


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    trace_id = _get_trace_id(request)
    details = [
        {"field": ".".join(str(loc) for loc in err.get("loc", [])), "message": err.get("msg", "")}
        for err in exc.errors()
    ]
    body = {
        "success": False,
        "message": "Validation error",
        "code": "VALIDATION_ERROR",
        "details": details,
        "trace_id": trace_id,
    }
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=body)


async def http_exception_handler(request: Request, exc) -> JSONResponse:
    from starlette.exceptions import HTTPException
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
    trace_id = _get_trace_id(request)
    logger.exception("unhandled_exception", error=str(exc), trace_id=trace_id)
    body = {
        "success": False,
        "message": "Internal server error",
        "code": "INTERNAL_ERROR",
        "details": None,
        "trace_id": trace_id,
    }
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=body)


def register_exception_handlers(app: FastAPI) -> None:
    from starlette.exceptions import HTTPException

    # Order matters: more specific first. SQLAlchemyError must be before generic Exception.
    app.add_exception_handler(SQLAlchemyError, database_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)
