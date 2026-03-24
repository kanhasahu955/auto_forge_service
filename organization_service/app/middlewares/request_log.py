"""Request logging middleware."""
from starlette.requests import Request

from app.core.config import get_config
from app.core.logging_config import get_logger

logger = get_logger("organization_service.request")


async def request_log_middleware(request: Request, call_next):
    response = await call_next(request)
    cfg = get_config()
    logger.info(
        "request",
        service=cfg.service_name,
        url=str(request.url),
        method=request.method,
        status_code=response.status_code,
        path=request.url.path,
    )
    return response
