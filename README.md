# AutoForge Platform — Microservices Backend

Unified coding assessment & practice platform.

📖 **[Complete Guide](docs/PLATFORM_GUIDE.md)** — flows, features, how to run, endpoints with request/response

## Core Services

| Service | Port | Responsibility |
|---------|------|----------------|
| **auth** | 8001 | User auth, JWT, RBAC |
| **organization** | 8007 | Tenants, orgs, teams, batches |
| **question** | 8002 | Question bank, types, tags, company sets |
| **practice** | 8008 | DSA practice, tracks, streaks |
| **assessment** | 8003 | Timed assessments, invites |
| **attempt** | 8004 | Submissions, autosave |
| **execution** (judge) | 8005 | Code run, judge orchestration |
| **contest** | 8009 | Contests, leaderboard |
| **interview** | 8010 | Interview IDE, live coding, AI |
| **reporting** | 8006 | Skill analytics, reports |
| **proctoring** | 8011 | Proctoring, risk events |
| **billing** | 8012 | Plans, subscriptions |
| **gateway** | 8000 | Routes to all services |

## Question Types

- **coding**: DSA, algorithms, data structures
- **sql**: joins, aggregation
- **mcq**: language fundamentals
- **debug**: fix broken code
- **project**: build API, fix UI bug
- **system_design**: architecture answer

## Git & GitHub

Commits use **conventional commits** (same rules as the `frontends` repo): Husky + Commitlint. After clone, run `npm install` once to enable hooks. See **[docs/GITHUB.md](docs/GITHUB.md)** for format and first push.

## Quick Start

```bash
cd backend
make dev-local   # Auto-install + start all services
# Gateway: http://localhost:8000
```

**Quick test (after services are up):**
```bash
curl http://localhost:8000/health
curl http://localhost:8000/
curl http://localhost:8000/api/v1/auth/health
```

**Docs:** Open http://localhost:8000/docs in a browser for curl examples and Swagger links.

## API Routes (via Gateway)

| Path | Service |
|------|---------|
| `/api/v1/auth/*` | auth |
| `/api/v1/organizations/*` | organization |
| `/api/v1/questions/*` | question |
| `/api/v1/practice/*` | practice |
| `/api/v1/assessments/*` | assessment |
| `/api/v1/attempts/*` | attempt |
| `/api/v1/judge/*` | execution |
| `/api/v1/contests/*` | contest |
| `/api/v1/interviews/*` | interview |
| `/api/v1/reports/*` | reporting |
| `/api/v1/proctoring/*` | proctoring |
| `/api/v1/billing/*` | billing |

## Workers

- **code-runner** — Sandbox execution
- **plagiarism** — Risk engine
- **analytics** — Usage processing
- **email** — Notifications
