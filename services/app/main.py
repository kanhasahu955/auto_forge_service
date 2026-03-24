"""
Auto Forge API Service — FastAPI + GraphQL
Modular, scalable, OOP, secure, single-route, isolated reusable.
"""
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from strawberry.fastapi import GraphQLRouter

from app.config import get_config
from app.core.database import close_db, init_db
from app.core.email import init_email
from app.core.exceptions import AppError
from app.core.logging import configure_logging, get_logger
from app.core.middlewares import RequestLoggingMiddleware
from app.core.session import SessionMiddleware, get_session_config
from app.core.streaming import create_sse_stream
from app.graphql.schema import schema
from app.modules import ROUTERS

log = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup/shutdown lifecycle."""
    cfg = get_config()
    configure_logging(log_level=cfg.log_level, use_json=cfg.log_json)
    log.info("startup", app=cfg.app_name, env=cfg.environment)
    init_db()
    init_email()
    yield
    await close_db()
    log.info("shutdown")


def create_app() -> FastAPI:
    cfg = get_config()
    prefix = cfg.api_prefix

    app = FastAPI(
        title=cfg.app_name,
        description="Auto Forge API — Modular microservices",
        version="0.1.0",
        docs_url=f"{prefix}/docs",
        redoc_url=f"{prefix}/redoc",
        openapi_url=f"{prefix}/openapi.json",
        lifespan=lifespan,
    )

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    # Middlewares — order: last added runs first
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(SessionMiddleware, **get_session_config())
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # GraphQL
    graphql_app = GraphQLRouter(schema, path="/")
    app.include_router(graphql_app, prefix=f"{prefix}/graphql")

    # Modular domain routes
    for _name, router in ROUTERS:
        app.include_router(router, prefix=prefix)

    @app.get("/")
    async def root() -> dict:
        return {"service": cfg.app_name, "api": prefix, "graphql": f"{prefix}/graphql", "docs": f"{prefix}/docs"}

    @app.get("/docs", include_in_schema=False)
    async def docs_redirect() -> RedirectResponse:
        return RedirectResponse(url=f"{prefix}/docs")

    @app.get("/redoc", include_in_schema=False)
    async def redoc_redirect() -> RedirectResponse:
        return RedirectResponse(url=f"{prefix}/redoc")

    # WebSocket
    @app.websocket(f"{prefix}/ws")
    async def ws_endpoint(websocket: WebSocket):
        from app.core.websocket import websocket_endpoint as ws_handler
        await ws_handler(websocket)

    # Streaming example (SSE)
    @app.get(f"{prefix}/stream")
    async def stream_example():
        async def gen():
            for i in range(5):
                yield {"count": i, "message": f"chunk {i}"}
                await asyncio.sleep(0.5)

        return create_sse_stream(gen())

    return app


app = create_app()
