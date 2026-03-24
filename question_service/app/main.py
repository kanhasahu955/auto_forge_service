"""Question bank — coding, SQL, mcq, debug, project, system_design."""
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_config

# Question types: coding (DSA/algorithms/ds), SQL (joins/aggregation), mcq, debug, project, system_design


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield


def create_app() -> FastAPI:
    cfg = get_config()
    app = FastAPI(
        title=cfg.app_name,
        description="Question bank: coding, SQL, mcq, debug, project, system_design. Company tags.",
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

    @app.get(f"{cfg.api_prefix}")
    async def list_questions(type: str | None = None, tags: str | None = None) -> dict:
        return {"items": [], "total": 0, "types": ["coding", "sql", "mcq", "debug", "project", "system_design"]}

    @app.get(f"{cfg.api_prefix}/{{id}}")
    async def get_question(id: str) -> dict:
        return {"id": id, "title": "Sample", "type": "coding", "sub_type": "dsa", "difficulty": "medium", "tags": []}

    @app.get(f"{cfg.api_prefix}/types")
    async def question_types() -> dict:
        return {
            "coding": ["dsa", "algorithms", "data_structures"],
            "sql": ["joins", "aggregation"],
            "mcq": ["language_fundamentals"],
            "debug": ["fix_broken_code"],
            "project": ["build_api", "fix_ui_bug"],
            "system_design": ["architecture_answer"],
        }

    return app


app = create_app()
