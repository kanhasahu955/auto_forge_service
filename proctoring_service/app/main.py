"""Proctoring service — events, risk signals, AI analysis."""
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
        description="Proctoring, risk events, suspicious behavior",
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

    @app.post(f"{cfg.api_prefix}/events")
    async def ingest_event() -> dict:
        return {"received": True}

    @app.get(f"{cfg.api_prefix}/attempts/{{attempt_id}}/report")
    async def suspicion_report(attempt_id: str) -> dict:
        return {"attempt_id": attempt_id, "risk_score": 0, "events": []}

    return app


app = create_app()
