"""Request logging middleware."""
from starlette.requests import Request

from app.core.config import get_config
from app.core.logging_config import get_logger

logger = get_logger("auth_service.request")


async def request_log_middleware(request: Request, call_next):
    """Log each request: service, url, method, status. Marks GraphQL requests."""
    response = await call_next(request)
    cfg = get_config()
    is_graphql = "graphql" in request.url.path.lower()
    logger.info(
        "request",
        service=cfg.service_name,
        url=str(request.url),
        method=request.method,
        status_code=response.status_code,
        path=request.url.path,
        graphql=is_graphql,
    )
    return response
