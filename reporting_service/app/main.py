"""Reporting service — analytics, dashboards, leaderboards."""
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_config


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield


def create_app() -> FastAPI:
    cfg = get_config()
    app = FastAPI(
        title=cfg.app_name,
        description="Analytics, reports, leaderboards",
        version="0.1.0",
        docs_url=f"{cfg.api_prefix}/docs",
        openapi_url=f"{cfg.api_prefix}/openapi.json",
        root_path=cfg.api_prefix,
        lifespan=lifespan,
    )
    app.add_middleware(CORSMiddleware, allow_origins=cfg.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

    @app.middleware("http")
    async def _log_req(request: Request, call_next):
        r = await call_next(request)
        ts = datetime.now(timezone.utc).strftime("%H:%M:%S.%f")[:-3]
        print(f"{ts} | {cfg.service_name} | {request.url} | {request.method} | {r.status_code}", flush=True)
        return r

    @app.get(f"{cfg.api_prefix}/health")
    async def health() -> dict:
        return {"status": "ok", "service": cfg.app_name}

    @app.get(f"{cfg.api_prefix}/reports/{{assessment_id}}")
    async def get_report(assessment_id: str) -> dict:
        return {"assessment_id": assessment_id, "summary": {}}

    @app.get(f"{cfg.api_prefix}/leaderboard")
    async def leaderboard() -> dict:
        return {"entries": [], "total": 0}

    return app


app = create_app()
