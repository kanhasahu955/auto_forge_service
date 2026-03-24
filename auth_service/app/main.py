"""Auth service — user/org management, JWT, RBAC."""
from typing import AsyncGenerator

from app.core.logging_config import get_logger, setup_logging

setup_logging()
logger = get_logger("auth_service")

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_config
from app.core.database import get_engine, init_db, set_session_factory
from app.middlewares.exception_handler import register_exception_handlers
from app.middlewares.rate_limit import setup_rate_limit
from app.middlewares.request_log import request_log_middleware
from app.middlewares.trace_id import trace_id_middleware
from app.graphql_config.router import GraphQLSessionMiddleware, get_graphql_router
from app.routes import metrics_router, router


async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    cfg = get_config()
    engine = None
    try:
        engine = get_engine()
        await init_db(engine)
        set_session_factory(engine)
        logger.info("database_connected", component="mysql", pool_size=cfg.database_pool_size)
    except Exception as e:
        logger.warning("database_connection_failed", component="mysql", error=str(e))

    from app.core.redis_client import check_redis_connected
    redis_ok, redis_msg = await check_redis_connected()
    if redis_ok:
        redis_host = cfg.redis_url.split("@")[-1] if "@" in cfg.redis_url else cfg.redis_url
        logger.info("redis_connected", component="redis", host=redis_host)
    else:
        logger.warning("redis_connection_failed", component="redis", error=redis_msg)

    ws_path = f"{cfg.api_prefix}{cfg.websocket_path}" if cfg.websocket_enabled else None
    logger.info("websocket_configured", component="websocket", enabled=cfg.websocket_enabled, path=ws_path)

    graphql_url = f"http://localhost:{cfg.port}{cfg.api_prefix}/graphql"
    logger.info("graphql_configured", component="graphql", endpoint=graphql_url, path=f"{cfg.api_prefix}/graphql")

    cors_origins_str = str(cfg.cors_origins)[:80] + "..." if len(str(cfg.cors_origins)) > 80 else str(cfg.cors_origins)
    logger.info("cors_configured", component="cors", origins=cors_origins_str, credentials=cfg.cors_allow_credentials, max_age=cfg.cors_max_age)

    logger.info("rate_limit_configured", component="security", enabled=cfg.rate_limit_enabled, default=cfg.rate_limit_default, auth=cfg.rate_limit_auth)
    api_key_status = "enabled" if cfg.api_key else "disabled"
    log_extra = {"component": "security", "api_key_auth": api_key_status, "header": cfg.api_key_header}
    if not cfg.api_key:
        log_extra["note"] = "rate limiting active"
    logger.info("api_key_configured", **log_extra)

    logger.info("auth_service_started", docs=f"http://localhost:{cfg.port}/docs", status=f"http://localhost:{cfg.port}{cfg.api_prefix}/status")
    yield
    logger.info("auth_service_shutting_down")
    if engine:
        await engine.dispose()
    from app.core.redis_client import redis_close
    await redis_close()
    logger.info("connections_closed", components=["database", "redis"])


def create_app() -> FastAPI:
    cfg = get_config()
    app = FastAPI(
        title="Auth Service API",
        description="""
## User authentication, JWT, refresh tokens, RBAC

REST API for user registration, login, token management, and role-based access control (RBAC).

### Features
- **Sign up / Log in** — Register with role (student, candidate, recruiter, etc.), authenticate with email/password
- **JWT tokens** — Access token (short-lived) + refresh token (stored in Redis)
- **Protected routes** — Use `Authorization: Bearer <token>` or `access_token` cookie
- **RBAC** — Admin endpoints require org_admin or super_admin role
- **Cookie support** — Pass `?set_cookie=true` on login/refresh to set HttpOnly cookie
- **WebSocket** — Realtime updates at `/ws`
- **GraphQL** — Alternative API at `/graphql`

### Authentication
1. **Login** (`POST /login`) — Get `access_token` and `refresh_token`
2. **Use token** — Add header `Authorization: Bearer <access_token>` for protected endpoints
3. **Refresh** — Use `POST /refresh` (Bearer) or `POST /refresh-token` (body) when access token expires

### Try it out
Click **Authorize** above, paste your access token, then call protected endpoints.
""",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
        swagger_ui_parameters={
            "persistAuthorization": True,
            "displayRequestDuration": True,
            "filter": True,
            "tryItOutEnabled": True,
        },
    )
    from app.openapi import custom_openapi
    from fastapi.openapi.utils import get_openapi as _default_openapi

    def _openapi():
        try:
            return custom_openapi(app)
        except Exception as e:
            logger.exception("openapi_schema_failed", error=str(e))
            return _default_openapi(
                title=app.title,
                version=app.version,
                description=app.description or "",
                routes=app.routes,
            )
    app.openapi = _openapi
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origins,
        allow_credentials=cfg.cors_allow_credentials,
        allow_methods=cfg.cors_allow_methods,
        allow_headers=cfg.cors_allow_headers,
        expose_headers=cfg.cors_expose_headers,
        max_age=cfg.cors_max_age,
    )

    register_exception_handlers(app)
    setup_rate_limit(app)

    # GraphQL session middleware (must run before GraphQL router)
    app.add_middleware(GraphQLSessionMiddleware, graphql_path="graphql")

    @app.middleware("http")
    async def _trace(request: Request, call_next):
        return await trace_id_middleware(request, call_next)

    @app.middleware("http")
    async def _log(request: Request, call_next):
        return await request_log_middleware(request, call_next)

    @app.get("/", include_in_schema=False)
    def root():
        """Redirect to Swagger docs."""
        return RedirectResponse(url="/docs")

    app.include_router(router)
    app.include_router(get_graphql_router(), prefix=cfg.api_prefix)
    if cfg.metrics_enabled:
        app.include_router(metrics_router)

    return app


app = create_app()
