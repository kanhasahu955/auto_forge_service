# Organization Service — Auto Forge

Organizations, team members, assessments, questions, candidate invitations, and evaluation reports for the Auto Forge platform.

---

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Environment Setup](#environment-setup)
- [Database Setup](#database-setup)
- [Run the Service](#run-the-service)
- [Project Structure](#project-structure)
- [Organization Flow](#organization-flow)
- [API Documentation](#api-documentation)
- [GraphQL](#graphql)
- [Troubleshooting](#troubleshooting)

---

## Overview

The Organization Service manages:

- **Organizations** — Companies, institutes, colleges (signup, CRUD)
- **Team members** — Owner, Admin, Recruiter, Interviewer with role-based access
- **Member invitations** — Invite team members by email before they sign up
- **Assessments** — Tests (e.g. "Backend Developer Test") with timer support
- **Questions** — Coding, MCQ, SQL types per assessment
- **Candidate invitations** — Invite candidates by email with unique links
- **Test attempts** — Candidate attempts with start/end timestamps
- **Reports** — Scores, percentage, rankings

It exposes **REST** and **GraphQL** APIs and uses **MySQL** and **Redis**.

---

## Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.12+ | Runtime |
| [uv](https://docs.astral.sh/uv/) | latest | Package manager (or `pip`) |
| MySQL | 8.0+ | Organizations, assessments, attempts |
| Redis | 6.0+ | Caching, sessions (optional) |

---

## Quick Start

```bash
cd organization_service
uv sync
cp .env.example .env   # Optional; loads backend/.env by default
uv run python run.py
```

Service: **http://localhost:8007**  
Swagger UI: **http://localhost:8007/docs**  
GraphQL: **http://localhost:8007/api/v1/organizations/graphql**

---

## Environment Setup

Config uses the `ORG_` prefix. Loads `backend/.env` first, then `organization_service/.env`.

### Required (minimal)

| Variable | Example | Description |
|----------|---------|-------------|
| `ORG_DATABASE_URL` | `mysql+aiomysql://root:password@localhost:3306/auto_forge` | MySQL connection |
| `ORG_REDIS_URL` | `redis://localhost:6379/0` | Redis (fallback: `REDIS_URL`) |

### Optional (defaults)

| Variable | Default | Description |
|----------|---------|-------------|
| `ORG_PORT` | `8007` | Service port |
| `ORG_HOST` | `0.0.0.0` | Bind address |
| `ORG_RELOAD` | `false` | Set `true` for dev auto-reload |
| `ORG_LOG_LEVEL` | `INFO` | Log level |
| `ORG_LOG_JSON` | `false` | JSON logs for production |

See [.env.example](.env.example) for the full list.

---

## Database Setup

1. **Create MySQL database** (if needed):
   ```sql
   CREATE DATABASE IF NOT EXISTS auto_forge CHARACTER SET utf8mb4;
   ```

2. **Tables are created on first run** via `Base.metadata.create_all`.

3. **Schema reference:** [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md)

---

## Run the Service

### Development

```bash
# From backend root
make organization

# Or directly
cd organization_service && ORG_RELOAD=true uv run python run.py
```

### Production

```bash
uv run python run.py
# or: uvicorn app.main:app --host 0.0.0.0 --port 8007 --workers 2
```

---

## Project Structure

```
organization_service/
├── app/
│   ├── core/              # Config, database, logging, Redis
│   ├── enums/             # OrgType, OrgStatus, MemberRole, QuestionType, etc.
│   ├── graphql/           # .graphql schema + examples (SDL)
│   ├── graphql_config/    # GraphQL resolvers, types, router
│   ├── middlewares/       # Trace ID, request log, exception handler
│   ├── models/            # SQLAlchemy models
│   ├── routes/            # REST endpoints (main + org_flow)
│   ├── schemas/           # Pydantic request/response schemas
│   └── utils/             # Token generation
├── docs/
│   ├── API_DOCUMENTATION.md   # Full REST + GraphQL reference
│   ├── ARCHITECTURE.md        # Design, models, flow
│   ├── DATABASE_SCHEMA.md     # Tables, relationships
│   └── ORGANIZATION_FLOW.md   # 8-step flow guide
├── scripts/
│   └── export_schema.py  # Export GraphQL schema to .graphql
├── .env.example
├── pyproject.toml
├── README.md
└── run.py
```

---

## Organization Flow

8-step flow: **Signup → Invite team → Create assessment → Add questions → Invite candidates → Attempt → Evaluate → Report**

| Step | Action | API |
|------|--------|-----|
| 1 | Organization signup | `POST /` |
| 2 | Invite team (Owner, Admin, Recruiter, Interviewer) | `POST /{org_id}/invitations` |
| 3 | Create assessment | `POST /{org_id}/assessments` |
| 4 | Add questions (Coding, MCQ, SQL) | `POST /{org_id}/assessments/{id}/questions` |
| 5 | Invite candidates by email | `POST /{org_id}/assessments/{id}/invitations` |
| 6 | Candidate starts attempt (timer) | `POST /{org_id}/assessments/{id}/attempts` |
| 7 | Submit answers, auto evaluation | `POST .../submissions`, `PATCH .../submit` |
| 8 | Report (scores, rankings) | `GET .../attempts/{id}/result` |

Details: [docs/ORGANIZATION_FLOW.md](docs/ORGANIZATION_FLOW.md)

---

## API Documentation

| Resource | Docs |
|----------|------|
| **Complete Guide** (PDF) | [docs/APPLICATION_GUIDE.html](docs/APPLICATION_GUIDE.html) — Open in browser → Print → Save as PDF |
| REST API | [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) |
| Swagger UI | http://localhost:8007/docs |
| ReDoc | http://localhost:8007/redoc |

The **Application Guide** includes architecture diagrams, workflow, real-world flow, and scalability design.

---

## GraphQL

**Endpoint:** `POST /api/v1/organizations/graphql`  
**Playground:** `GET /api/v1/organizations/graphql`

- **Queries:** `health`, `organizations`, `organization`, `activities`, `assessments`, `questions`, `testAttempts`, `attemptResult`, …
- **Mutations:** `createOrganization`, `inviteMember`, `createAssessment`, `addQuestion`, `inviteCandidate`, `startAttempt`, …

Schema SDL: [app/graphql/schema.graphql](app/graphql/schema.graphql)  
Examples: [app/graphql/examples.graphql](app/graphql/examples.graphql)

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Database not initialized | Ensure MySQL is running and `ORG_DATABASE_URL` is correct |
| Redis connection failed | Check `ORG_REDIS_URL`; service still runs if Redis is optional |
| Port 8007 in use | Change `ORG_PORT` in `.env` |
| Tables missing | Restart service; tables are created on startup |

---

## License

Part of Auto Forge platform.
