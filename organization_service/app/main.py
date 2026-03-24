"""Organization service — tenants, orgs, teams, batches."""
from typing import AsyncGenerator

from app.core.logging_config import get_logger, setup_logging

setup_logging()
logger = get_logger("organization_service")

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_config
from app.core.database import get_engine, init_db, set_session_factory
from app.core.database_exceptions import format_database_error
from app.graphql_config.router import GraphQLSessionMiddleware, get_graphql_router
from app.middlewares.exception_handler import register_exception_handlers
from app.middlewares.request_log import request_log_middleware
from app.middlewares.trace_id import trace_id_middleware
from app.routes import router


async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    cfg = get_config()
    engine = None
    try:
        engine = get_engine()
        await init_db(engine)
        set_session_factory(engine)
        logger.info("database_connected", component="mysql", pool_size=cfg.database_pool_size)
    except Exception as e:
        try:
            info = format_database_error(e)
            logger.warning(
                "database_connection_failed",
                component="mysql",
                code=info.code,
                message=info.message,
                fix_hints=info.fix_hints,
                raw_error=(info.raw_error or str(e))[:500],
            )
        except Exception:
            logger.warning("database_connection_failed", component="mysql", error=str(e))

    from app.core.redis_client import check_redis_connected
    redis_ok, redis_msg = await check_redis_connected()
    if redis_ok:
        redis_host = cfg.redis_url.split("@")[-1] if "@" in cfg.redis_url else cfg.redis_url
        logger.info("redis_connected", component="redis", host=redis_host)
    else:
        logger.warning("redis_connection_failed", component="redis", error=redis_msg)

    cors_origins_str = str(cfg.cors_origins)[:80] + "..." if len(str(cfg.cors_origins)) > 80 else str(cfg.cors_origins)
    logger.info("cors_configured", component="cors", origins=cors_origins_str, credentials=cfg.cors_allow_credentials)

    graphql_url = f"http://localhost:{cfg.port}{cfg.api_prefix}/graphql"
    logger.info("graphql_configured", component="graphql", endpoint=graphql_url)
    logger.info("organization_service_started", docs=f"http://localhost:{cfg.port}/docs", status=f"http://localhost:{cfg.port}{cfg.api_prefix}/status")
    yield
    logger.info("organization_service_shutting_down")
    if engine:
        await engine.dispose()
    from app.core.redis_client import redis_close
    await redis_close()
    logger.info("connections_closed", components=["database", "redis"])


def create_app() -> FastAPI:
    cfg = get_config()
    app = FastAPI(
        title="Organization Service API",
        description="""
Tenants, organizations, teams, batches for Auto Forge platform.

**GraphQL** — Use the **GraphQL** tag in Swagger to run queries, or open [GraphQL Playground](/api/v1/organizations/graphql) in a new tab.
        """.strip(),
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
    app.add_middleware(GraphQLSessionMiddleware, graphql_path="graphql")

    @app.middleware("http")
    async def _trace(request: Request, call_next):
        return await trace_id_middleware(request, call_next)

    @app.middleware("http")
    async def _log(request: Request, call_next):
        return await request_log_middleware(request, call_next)

    @app.get("/", include_in_schema=False)
    def root():
        return RedirectResponse(url="/docs")

    # GraphQL must be registered before REST so /graphql is not caught by /{org_id}
    app.include_router(get_graphql_router(), prefix=cfg.api_prefix)
    app.include_router(router)
    return app


app = create_app()
