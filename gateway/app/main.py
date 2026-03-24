"""
AutoForge Gateway — Routes /api/** to all core services.
"""
import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import AsyncGenerator
import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

# CORS — frontend origins from env (AutoForge :3000, interview-agent :3001)
_CORS_ORIGINS_RAW = os.getenv(
    "CORS_ORIGINS",
    '["http://localhost:3000","http://localhost:3001","http://127.0.0.1:3000","http://127.0.0.1:3001"]',
)
CORS_ORIGINS = json.loads(_CORS_ORIGINS_RAW) if isinstance(_CORS_ORIGINS_RAW, str) else _CORS_ORIGINS_RAW

log = logging.getLogger("gateway")
log.setLevel(logging.INFO)
log.propagate = False
_h = logging.StreamHandler()
_h.setFormatter(logging.Formatter("%(message)s"))
log.addHandler(_h)

# Service URLs (env override in Docker)
SERVICES = {
    "auth": os.getenv("AUTH_URL", "http://localhost:8001"),
    "organization": os.getenv("ORGANIZATION_URL", "http://localhost:8007"),
    "question": os.getenv("QUESTION_URL", "http://localhost:8002"),
    "practice": os.getenv("PRACTICE_URL", "http://localhost:8008"),
    "assessment": os.getenv("ASSESSMENT_URL", "http://localhost:8003"),
    "attempt": os.getenv("ATTEMPT_URL", "http://localhost:8004"),
    "execution": os.getenv("EXECUTION_URL", "http://localhost:8005"),  # judge
    "contest": os.getenv("CONTEST_URL", "http://localhost:8009"),
    "interview": os.getenv("INTERVIEW_URL", "http://localhost:8010"),
    "reporting": os.getenv("REPORTING_URL", "http://localhost:8006"),
    "proctoring": os.getenv("PROCTORING_URL", "http://localhost:8011"),
    "billing": os.getenv("BILLING_URL", "http://localhost:8012"),
}

ROUTES = [
    ("auth", "/api/v1/auth"),
    ("organization", "/api/v1/organizations"),
    ("question", "/api/v1/questions"),
    ("practice", "/api/v1/practice"),
    ("assessment", "/api/v1/assessments"),
    ("attempt", "/api/v1/attempts"),
    ("execution", "/api/v1/judge"),
    ("execution", "/api/v1/execution"),
    ("contest", "/api/v1/contests"),
    ("interview", "/api/v1/interviews"),
    ("reporting", "/api/v1/reports"),
    ("proctoring", "/api/v1/proctoring"),
    ("billing", "/api/v1/billing"),
]

_http: httpx.AsyncClient | None = None


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    global _http
    _http = httpx.AsyncClient(timeout=60.0, follow_redirects=False)
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S.%f")[:-3]
    log.info("%s | gateway | http://localhost:8000 ready | startup | OK", ts)
    yield
    await _http.aclose()


app = FastAPI(
    title="AutoForge Gateway",
    description="Routes to all core services",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_all_requests(request: Request, call_next):
    """Log direct gateway routes (/ and /docs) in single line."""
    if not request.url.path.startswith("/api/"):
        response = await call_next(request)
        ts = datetime.now(timezone.utc).strftime("%H:%M:%S.%f")[:-3]
        log.info("%s | gateway | %s | %s | %d", ts, str(request.url), request.method, response.status_code)
        return response
    return await call_next(request)


def _target_for(path: str) -> tuple[str, str, str, str] | None:
    """Returns (base_url, rewrite_path, service_name, prefix) or None."""
    for svc, prefix in ROUTES:
        if path.startswith(prefix):
            return SERVICES[svc], path, svc, prefix
    return None


@app.get("/")
async def index() -> dict:
    return {
        "service": "AutoForge Gateway",
        "status": "ok",
        "base": "http://localhost:8000",
        "routes": {
            "auth": "/api/v1/auth",
            "organizations": "/api/v1/organizations",
            "questions": "/api/v1/questions",
            "practice": "/api/v1/practice",
            "assessments": "/api/v1/assessments",
            "attempts": "/api/v1/attempts",
            "execution": "/api/v1/judge",
            "contests": "/api/v1/contests",
            "interviews": "/api/v1/interviews",
            "reports": "/api/v1/reports",
            "proctoring": "/api/v1/proctoring",
            "billing": "/api/v1/billing",
        },
    }


@app.get("/health", include_in_schema=False)
async def health() -> dict:
    """Quick connectivity check."""
    return {"status": "ok", "service": "gateway"}


@app.get("/docs", include_in_schema=False)
async def docs_page() -> HTMLResponse:
    """Docs index — links to all services and curl examples."""
    html = """
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>AutoForge API Docs</title>
<style>body{font-family:system-ui;max-width:800px;margin:2rem auto;padding:0 1rem}
code{background:#f0f0f0;padding:2px 6px;border-radius:4px}
pre{background:#1e1e1e;color:#d4d4d4;padding:1rem;overflow-x:auto;border-radius:8px}
a{color:#0066cc}h2{margin-top:2rem}</style>
</head>
<body>
<h1>AutoForge API — Docs & Quick Test</h1>
<p>Base URL: <code>http://localhost:8000</code></p>

<h2>Quick test (copy & paste)</h2>
<pre>curl http://localhost:8000/health
curl http://localhost:8000/
curl http://localhost:8000/api/v1/auth/health
curl http://localhost:8000/api/v1/questions
curl http://localhost:8000/api/v1/organizations</pre>

<h2>Swagger UI (per service)</h2>
<ul>
<li><a href="/api/v1/auth/docs" target="_blank">Auth API Docs</a></li>
<li><a href="/api/v1/questions/docs" target="_blank">Question API Docs</a></li>
<li><a href="/api/v1/organizations/docs" target="_blank">Organization API Docs</a></li>
<li><a href="/api/v1/practice/docs" target="_blank">Practice API Docs</a></li>
<li><a href="/api/v1/assessments/docs" target="_blank">Assessment API Docs</a></li>
<li><a href="/api/v1/attempts/docs" target="_blank">Attempt API Docs</a></li>
<li><a href="/api/v1/judge/docs" target="_blank">Judge API Docs</a></li>
<li><a href="/api/v1/contests/docs" target="_blank">Contest API Docs</a></li>
<li><a href="/api/v1/interviews/docs" target="_blank">Interview API Docs</a></li>
<li><a href="/api/v1/reports/docs" target="_blank">Reporting API Docs</a></li>
<li><a href="/api/v1/proctoring/docs" target="_blank">Proctoring API Docs</a></li>
<li><a href="/api/v1/billing/docs" target="_blank">Billing API Docs</a></li>
</ul>

<h2>Direct Swagger (bypass gateway — if above links fail)</h2>
<ul>
<li><a href="http://localhost:8001/api/v1/auth/docs" target="_blank">Auth (8001)</a></li>
<li><a href="http://localhost:8002/api/v1/questions/docs" target="_blank">Question (8002)</a></li>
<li><a href="http://localhost:8007/api/v1/organizations/docs" target="_blank">Organization (8007)</a></li>
<li><a href="http://localhost:8008/api/v1/practice/docs" target="_blank">Practice (8008)</a></li>
<li><a href="http://localhost:8003/api/v1/assessments/docs" target="_blank">Assessment (8003)</a></li>
<li><a href="http://localhost:8004/api/v1/attempts/docs" target="_blank">Attempt (8004)</a></li>
<li><a href="http://localhost:8005/api/v1/judge/docs" target="_blank">Judge (8005)</a></li>
<li><a href="http://localhost:8009/api/v1/contests/docs" target="_blank">Contest (8009)</a></li>
<li><a href="http://localhost:8010/api/v1/interviews/docs" target="_blank">Interview (8010)</a></li>
<li><a href="http://localhost:8006/api/v1/reports/docs" target="_blank">Reporting (8006)</a></li>
<li><a href="http://localhost:8011/api/v1/proctoring/docs" target="_blank">Proctoring (8011)</a></li>
<li><a href="http://localhost:8012/api/v1/billing/docs" target="_blank">Billing (8012)</a></li>
</ul>
</body>
</html>
"""
    return HTMLResponse(content=html)


def _log_request(
    method: str,
    full_path: str,
    query: str,
    svc: str,
    status: int | None,
    error: str | None = None,
) -> None:
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S.%f")[:-3]
    url = f"http://localhost:8000{full_path}" + (f"?{query}" if query else "")
    if error:
        log.warning("%s | %s | %s | %s | 502", ts, svc, url, method)
    else:
        log.info("%s | %s | %s | %s | %d", ts, svc, url, method, status or 0)


@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"], include_in_schema=False)
async def proxy_api(request: Request, path: str) -> Response:
    full_path = f"/api/{path}"
    qs = str(request.url.query)
    target = _target_for(full_path)
    if not target:
        ts = datetime.now(timezone.utc).strftime("%H:%M:%S.%f")[:-3]
        url_display = f"http://localhost:8000{full_path}" + (f"?{qs}" if qs else "")
        log.warning("%s | (none) | %s | %s | 404", ts, url_display, request.method)
        return JSONResponse(status_code=404, content={"detail": f"No route for {full_path}"})
    base_url, rewrite_path, svc, prefix = target
    suffix = f"?{qs}" if qs else ""
    url = f"{base_url}{rewrite_path}{suffix}"
    body = await request.body() if request.method in ("POST", "PUT", "PATCH") else None
    forwarded_headers = [
        (k, v) for k, v in request.headers.items()
        if k.lower() not in ("host", "content-length")
    ]
    forwarded_headers.append(("X-Forwarded-Host", request.headers.get("host", "localhost:8000")))
    forwarded_headers.append(("X-Forwarded-Proto", request.url.scheme or "http"))
    forwarded_headers.append(("X-Forwarded-Prefix", prefix))
    try:
        r = await _http.request(
            request.method,
            url,
            content=body,
            headers=forwarded_headers,
        )
        _log_request(request.method, full_path, qs, svc, r.status_code)
        return Response(content=r.content, status_code=r.status_code, headers=dict(r.headers))
    except Exception as e:
        _log_request(request.method, full_path, qs, svc, None, error=str(e))
        return JSONResponse(status_code=502, content={"error": str(e)})
