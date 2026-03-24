# Configuration Guide

All configuration uses the `API_` env prefix. Copy `.env.example` to `.env`.

## Email

| Variable | Default | Description |
|----------|---------|-------------|
| `API_MAIL_ENABLED` | false | Enable email sending |
| `API_MAIL_HOST` | smtp.gmail.com | SMTP host |
| `API_MAIL_PORT` | 587 | SMTP port |
| `API_MAIL_USERNAME` | | SMTP username |
| `API_MAIL_PASSWORD` | | SMTP password |
| `API_MAIL_FROM_EMAIL` | noreply@autoforge.local | From address |
| `API_MAIL_TEMPLATES_DIR` | templates/email | Jinja2 templates dir |

**Usage:**
```python
from app.core.email import send_templated_email
await send_templated_email(
    to="user@example.com",
    subject="Welcome!",
    template_name="welcome.html",
    name="User",
    message="Thanks for signing up.",
    app_name="Auto Forge",
    title="Welcome",
)
```

## Database

| Variable | Default | Description |
|----------|---------|-------------|
| `API_DATABASE_URL` | sqlite+aiosqlite:///./data/auto_forge.db | Async SQLAlchemy URL |
| `API_DATABASE_ECHO` | false | Log SQL queries |
| `API_DATABASE_POOL_SIZE` | 10 | Connection pool size |

**PostgreSQL:** `postgresql+asyncpg://user:pass@host:5432/dbname`

**Usage:**
```python
from app.core.database import get_session
async with get_session() as session:
    # use session
    pass
```

## Logging

| Variable | Default | Description |
|----------|---------|-------------|
| `API_LOG_LEVEL` | INFO | debug, info, warning, error |
| `API_LOG_JSON` | false | JSON (prod) vs colored (dev) |
| `API_LOG_REQUEST_ID` | true | Add x-request-id to requests |

## Sessions

| Variable | Default | Description |
|----------|---------|-------------|
| `API_SESSION_SECRET_KEY` | | Min 32 chars for signing |
| `API_SESSION_COOKIE_NAME` | session | Cookie name |
| `API_SESSION_MAX_AGE_SECONDS` | 604800 | 7 days |
| `API_SESSION_SAME_SITE` | lax | lax \| strict \| none |
| `API_SESSION_HTTPS_ONLY` | false | Secure cookie |

**Usage:**
```python
from app.core.session import get_session

@router.get("/example")
async def example(request: Request):
    session = get_session(request)
    session["user_id"] = "123"
```

## WebSocket

| Variable | Default | Description |
|----------|---------|-------------|
| `API_WEBSOCKET_PING_INTERVAL` | 20.0 | Seconds |
| `API_WEBSOCKET_PING_TIMEOUT` | 20.0 | Seconds |

**Endpoint:** `GET /api/v1/ws`

## Streaming

**SSE example:** `GET /api/v1/stream`

```python
from app.core.streaming import create_sse_stream

async def gen():
    for i in range(10):
        yield {"count": i}
        await asyncio.sleep(1)

return create_sse_stream(gen())
```
