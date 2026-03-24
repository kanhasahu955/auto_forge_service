# Auth Service — Auto Forge

User authentication, JWT, refresh tokens, RBAC for the Auto Forge platform.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Environment Setup](#environment-setup)
- [Database Setup](#database-setup)
- [Run the Service](#run-the-service)
- [API Documentation](#api-documentation)
- [Test the API](#test-the-api)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.12+ | Runtime |
| [uv](https://docs.astral.sh/uv/) | latest | Package manager (or `pip`) |
| MySQL | 8.0+ | User data, orgs |
| Redis | 6.0+ | Refresh tokens, rate limiting |

**Install uv (optional):**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Quick Start

```bash
# 1. Clone/navigate to auth_service
cd auth_service

# 2. Install dependencies
uv sync
# or: pip install -e .

# 3. Copy env file and set DATABASE_URL + REDIS_URL
cp .env.example .env

# 4. Create MySQL database (skip if you already have auto_forge)
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS auto_forge CHARACTER SET utf8mb4;"

# 5. Run (tables auto-created on first start)
uv run python run.py
# or: uv run auth-serve
```

Service runs at **http://localhost:8001**

---

## Environment Setup

All config uses the `AUTH_` prefix. Copy `.env.example` to `.env` and adjust:

```bash
cp .env.example .env
```

### Required (minimal)

| Variable | Example | Description |
|----------|---------|-------------|
| `AUTH_DATABASE_URL` | `mysql+aiomysql://root:password@localhost:3306/auto_forge` | MySQL connection string |
| `AUTH_REDIS_URL` | `redis://localhost:6379/0` | Redis for refresh tokens & rate limit |
| `AUTH_JWT_SECRET` | `your-secret-key-min-32-chars` | **Change in production** |

### Optional (defaults work for dev)

| Variable | Default | Description |
|----------|---------|-------------|
| `AUTH_HOST` | `0.0.0.0` | Bind address |
| `AUTH_PORT` | `8001` | Port |
| `AUTH_RELOAD` | `false` | Set `true` for dev auto-reload |
| `AUTH_WORKERS` | `1` | Uvicorn workers (use 2+ in prod) |

Full list: see [.env.example](.env.example).

---

## Database Setup

1. **Create MySQL database:**
   ```sql
   CREATE DATABASE IF NOT EXISTS auto_forge CHARACTER SET utf8mb4;
   ```

2. **Tables are created automatically** on first run (`Base.metadata.create_all`).

3. **Export schema (optional):**
   ```bash
   uv run python scripts/export_sql_schema.py
   ```
   Output: `schema/schema.sql`

---

## Run the Service

### Local (development)

```bash
# Auto-reload on code changes
AUTH_RELOAD=true uv run python run.py

# Or using the installed script
uv run auth-serve
```

### Production

```bash
AUTH_WORKERS=4 uv run python run.py
```

### Docker

```bash
docker build -t auth-service .
docker run -p 8001:8001 \
  -e AUTH_DATABASE_URL="mysql+aiomysql://user:pass@host:3306/auto_forge" \
  -e AUTH_REDIS_URL="redis://redis:6379/0" \
  -e AUTH_JWT_SECRET="your-secret" \
  auth-service
```

---

## API Documentation

After starting the service:

| URL | Description |
|-----|-------------|
| http://localhost:8001/docs | Swagger UI (interactive) |
| http://localhost:8001/redoc | ReDoc |
| http://localhost:8001/api/v1/auth/status | Connection status (DB, Redis, WebSocket) |
| http://localhost:8001/openapi.json | OpenAPI JSON |
| http://localhost:8001/api/v1/auth/graphql | GraphQL Playground |

**Complete API reference (REST + GraphQL, with request/response formats and cURL examples):** [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)

---

## Test the API

### Health check

```bash
curl http://localhost:8001/api/v1/auth/health
```

### Register

```bash
curl -X POST http://localhost:8001/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123","name":"Test User","role":"student"}'
```

### Login

```bash
curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123"}'
```

### Get current user (use `access_token` from login)

```bash
curl http://localhost:8001/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## Project Structure

```
auth_service/
├── run.py                 # Entrypoint: uv run python run.py
├── pyproject.toml         # Dependencies, auth-serve script
├── .env.example           # Copy to .env
├── README.md              # This file
├── app/
│   ├── main.py            # FastAPI app, lifespan
│   ├── openapi.py         # Swagger/OpenAPI config
│   ├── core/               # Config, DB, security, RBAC, Redis
│   ├── models/             # SQLAlchemy (User, Organization)
│   ├── schemas/            # Pydantic (request/response)
│   ├── controllers/        # Route handlers
│   ├── services/          # Auth, mail, refresh token
│   ├── routes/             # REST endpoints
│   ├── graphql/            # Strawberry GraphQL
│   ├── middlewares/       # Rate limit, trace, logs
│   └── utils/              # Security, validators, cookies
├── scripts/
│   ├── export_schema.py   # Export GraphQL schema
│   └── export_sql_schema.py # Export MySQL DDL
└── schema/
    └── schema.sql         # Generated MySQL schema
```

---

## Troubleshooting

### "Connection failed" in browser

1. **Service not running** — Start it: `uv run python run.py` (keep the terminal open).
2. **Check prerequisites** — Run `uv run python scripts/check_dev.py` to verify MySQL and Redis.
3. **Try root URL** — http://localhost:8001/ redirects to docs.
4. **Wrong port** — Default is 8001. Check with `lsof -i :8001`.

### "Database not initialized" / startup crash

Ensure MySQL is running and `AUTH_DATABASE_URL` in `.env` is correct. The database `auto_forge` must exist.

### "Connection refused" (Redis)

Start Redis: `redis-server` or `docker run -p 6379:6379 redis`. Rate limiting falls back to in-memory if Redis is unavailable.

### Port 8001 already in use

```bash
AUTH_PORT=8002 uv run python run.py
```

### Tables not created

The app creates tables on startup. If schema changed, drop and recreate the database, or use Alembic for migrations.

---

## License

Proprietary — Auto Forge.
