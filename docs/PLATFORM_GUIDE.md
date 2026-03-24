# AutoForge Platform — Complete Guide

## 1. What Is This Application?

**AutoForge** is a **unified coding assessment and practice platform** for:

- **Students & job seekers** — Practice DSA, participate in contests, prepare for interviews
- **Recruiters & HR** — Create assessments, invite candidates, screen at scale
- **Colleges & institutes** — Manage batches, run exams, track progress
- **Companies** — Conduct live technical interviews, evaluate work samples

It combines features from **LeetCode**, **HackerRank**, **CodeSignal**, **Codility**, **DevSkiller**, and similar platforms into one microservices backend.

---

## 2. What It Will Do

| Domain | Capability |
|--------|------------|
| **Practice** | DSA problems, topic tracks, daily streaks, company-wise question sets |
| **Assessment** | Timed tests, MCQ + coding + SQL + debug, sectioned tests, invite links |
| **Contest** | Scheduled contests, rankings, leaderboard (real-time) |
| **Interview** | Live coding rooms, shared editor, pair programming, AI-assisted |
| **Proctoring** | Tab switch, webcam events, risk signals, AI analysis |
| **Reporting** | Skill analytics, test reports, shortlisting |
| **Billing** | Plans, subscriptions, org-level access control |

---

## 3. How It Can Be Helpful

| User | Benefit |
|------|---------|
| **Candidate** | Single place for practice + assessments + interviews; streaks, leaderboards |
| **Recruiter** | Build tests, invite, see reports, shortlist, no tool sprawl |
| **Institute** | Batch management, proctored exams, analytics |
| **Platform owner** | Multi-tenant SaaS, billing, extensibility |

---

## 4. Complete User Flows

### 4.1 Practice Flow

```
Register → Select track → Solve question → Code runs in sandbox → Result stored
  → Update streak/rating/mastery → View hints/editorial → Recommendations
```

### 4.2 Assessment Flow

```
Recruiter creates assessment → Adds sections/questions → Invites candidates
  → Candidate starts attempt → Timer + autosave + proctoring events
  → Submit / auto-submit → Judge runs → Score → Recruiter sees report → Shortlist
```

### 4.3 Interview Flow

```
Recruiter opens/schedules room → Candidate joins → Shared editor/whiteboard/video
  → Interviewer observes → Fills rubric → Result saved
```

### 4.4 Contest Flow

```
Admin creates contest → Users register → Window opens → Submissions scored
  → Rankings applied → Leaderboard frozen/unfrozen → Post-contest analysis
```

---

## 5. Features by Module

| Feature | Module | Description |
|---------|--------|--------------|
| DSA practice | practice | Tracks, topic sheets, streaks |
| Contests | contest | Timed events, leaderboard |
| Coding assessments | assessment | Timed tests, sections |
| Interview IDE | interview | Live coding, pair programming |
| Work sample projects | question | project-question type |
| Plagiarism detection | risk engine | Code similarity (worker) |
| Proctoring | proctoring | Events, risk signals |
| Skill analytics | reporting | Reports, dashboards |
| Company question sets | question | Tags on questions |
| Coding playback | attempt | Event timeline (future) |
| Leaderboard | contest | Redis + MySQL |
| AI interview | interview | AI module (future) |

---

## 6. How to Run

### Prerequisites

- Python 3.12+
- Docker & Docker Compose (for full stack)
- MySQL 8.0 (for local dev without Docker)
- Redis (for local dev without Docker)

### Option 1: Docker (recommended)

```bash
cd backend
make dev
```

- Starts MySQL, Redis, all 12 services with hot reload
- Gateway: **http://localhost:8000**
- Ctrl+C to stop

### Option 2: Docker detached

```bash
make docker-up
# http://localhost:8000
make docker-down   # stop
```

### Option 3: Local (without Docker)

```bash
# Ensure MySQL (auto_FORGE) and Redis are running
make install
make dev-local
```

Uses honcho to run all services. Gateway: **http://localhost:8000**

### Option 4: Single service

```bash
make auth      # 8001
make gateway   # 8000 — routes to services
```

### Environment

```bash
cp .env.example .env
# Edit .env — set MySQL password, Redis, JWT secret
```

---

## 7. API Base URL

All requests go through the **Gateway**: `http://localhost:8000`

All API paths are prefixed with: `/api/v1`

---

## 8. Detailed Endpoints

### 8.1 Auth Service (`/api/v1/auth`)

| Method | Path | Description | Auth | Request | Response |
|--------|------|-------------|------|---------|----------|
| GET | `/api/v1/auth/health` | Health check | — | — | `{"status":"ok","service":"auth-service"}` |
| POST | `/api/v1/auth/register` | Register user | — | `{"email":"...","name":"...","password":"..."}` (min 8 chars) | `{"id":"...","email":"...","name":"..."}` |
| POST | `/api/v1/auth/login` | Login | — | `{"email":"...","password":"..."}` | `{"access_token":"...","token_type":"bearer","expires_in":3600}` |
| GET | `/api/v1/auth/me` | Current user | Bearer | — | `{"id":"...","email":"...","name":"..."}` |
| POST | `/api/v1/auth/refresh` | New access token | Bearer | — | `{"access_token":"...","token_type":"bearer","expires_in":3600}` |

**Examples:**

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","name":"Test User","password":"secret123"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"secret123"}'

# Get current user (use token from login)
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer <access_token>"
```

---

### 8.2 Organization Service (`/api/v1/organizations`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/organizations/health` | Health check | — | `{"status":"ok","service":"organization-service"}` |
| GET | `/api/v1/organizations` | List orgs | — | `{"items":[],"total":0}` |
| GET | `/api/v1/organizations/{org_id}/teams` | List teams in org | — | `{"org_id":"...","teams":[]}` |

**Example:**

```bash
curl http://localhost:8000/api/v1/organizations
```

---

### 8.3 Question Service (`/api/v1/questions`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/questions/health` | Health check | — | `{"status":"ok","service":"question-service"}` |
| GET | `/api/v1/questions` | List questions | Query: `?type=coding&tags=dp` | `{"items":[],"total":0,"types":["coding","sql","mcq",...]}` |
| GET | `/api/v1/questions/{id}` | Get question | — | `{"id":"...","title":"...","type":"coding","sub_type":"dsa","difficulty":"medium","tags":[]}` |
| GET | `/api/v1/questions/types` | Question type schema | — | `{"coding":["dsa","algorithms","data_structures"],"sql":["joins","aggregation"],...}` |

**Example:**

```bash
curl "http://localhost:8000/api/v1/questions?type=coding"
curl http://localhost:8000/api/v1/questions/types
```

---

### 8.4 Practice Service (`/api/v1/practice`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/practice/health` | Health check | — | `{"status":"ok","service":"practice-service"}` |
| GET | `/api/v1/practice/tracks` | List tracks | — | `{"items":[],"total":0}` |
| GET | `/api/v1/practice/me/streak` | User streak (auth) | — | `{"current_streak":0,"longest_streak":0}` |

**Example:**

```bash
curl http://localhost:8000/api/v1/practice/tracks
```

---

### 8.5 Assessment Service (`/api/v1/assessments`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/assessments/health` | Health check | — | `{"status":"ok","service":"assessment-service"}` |
| GET | `/api/v1/assessments/assessments` | List assessments | — | `{"items":[],"total":0}` |
| POST | `/api/v1/assessments/assessments` | Create assessment | `{"title":"...","duration_minutes":60}` | `{"message":"Assessment created — WIP"}` (WIP) |

**Example:**

```bash
curl http://localhost:8000/api/v1/assessments/assessments
curl -X POST http://localhost:8000/api/v1/assessments/assessments \
  -H "Content-Type: application/json" \
  -d '{"title":"SDE Screening","duration_minutes":60}'
```

---

### 8.6 Attempt Service (`/api/v1/attempts`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/attempts/health` | Health check | — | `{"status":"ok","service":"attempt-service"}` |
| POST | `/api/v1/attempts/attempts` | Create attempt | `{"assessment_id":"..."}` | `{"message":"Attempt created — WIP"}` (WIP) |
| POST | `/api/v1/attempts/attempts/{id}/submissions` | Submit answer | `{"question_id":"...","code":"..."}` | `{"message":"Submission enqueued — WIP"}` (WIP) |
| WebSocket | `/api/v1/attempts/ws` | Autosave connection | — | `{"type":"connected"}` |

**Example:**

```bash
curl -X POST http://localhost:8000/api/v1/attempts/attempts \
  -H "Content-Type: application/json" \
  -d '{"assessment_id":"abc123"}'
```

---

### 8.7 Execution / Judge Service (`/api/v1/judge`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/judge/health` | Health check | — | `{"status":"ok","service":"judge-service"}` |
| POST | `/api/v1/judge/execute` | Run code | `{"submission_id":"...","language":"python","source_code":"...","test_case_ids":[]}` | `{"job_id":"wip","status":"queued"}` |
| GET | `/api/v1/judge/jobs/{job_id}` | Job status | — | `{"job_id":"...","status":"pending"}` |

**Example:**

```bash
curl -X POST http://localhost:8000/api/v1/judge/execute \
  -H "Content-Type: application/json" \
  -d '{"language":"python","source_code":"print(1+1)","test_case_ids":[]}'
```

---

### 8.8 Contest Service (`/api/v1/contests`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/contests/health` | Health check | — | `{"status":"ok","service":"contest-service"}` |
| GET | `/api/v1/contests` | List contests | — | `{"items":[],"total":0}` |
| GET | `/api/v1/contests/{contest_id}/leaderboard` | Leaderboard | — | `{"contest_id":"...","entries":[]}` |

**Example:**

```bash
curl http://localhost:8000/api/v1/contests
curl http://localhost:8000/api/v1/contests/abc/leaderboard
```

---

### 8.9 Interview Service (`/api/v1/interviews`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/interviews/health` | Health check | — | `{"status":"ok","service":"interview-service"}` |
| POST | `/api/v1/interviews/rooms` | Create room | `{}` | `{"room_id":"wip","ws_url":"/ws"}` |
| WebSocket | `/api/v1/interviews/ws/{room_id}` | Join room | — | `{"type":"joined","room_id":"..."}` |

**Example:**

```bash
curl -X POST http://localhost:8000/api/v1/interviews/rooms
# WebSocket: ws://localhost:8000/api/v1/interviews/ws/{room_id}
```

---

### 8.10 Reporting Service (`/api/v1/reports`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/reports/health` | Health check | — | `{"status":"ok","service":"reporting-service"}` |
| GET | `/api/v1/reports/reports/{assessment_id}` | Assessment report | — | `{"assessment_id":"...","summary":{}}` |
| GET | `/api/v1/reports/leaderboard` | Global leaderboard | — | `{"entries":[],"total":0}` |

**Example:**

```bash
curl http://localhost:8000/api/v1/reports/reports/assess-123
curl http://localhost:8000/api/v1/reports/leaderboard
```

---

### 8.11 Proctoring Service (`/api/v1/proctoring`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/proctoring/health` | Health check | — | `{"status":"ok","service":"proctoring-service"}` |
| POST | `/api/v1/proctoring/events` | Ingest event | `{"attempt_id":"...","type":"tab_switch","timestamp":"..."}` | `{"received":true}` |
| GET | `/api/v1/proctoring/attempts/{attempt_id}/report` | Suspicion report | — | `{"attempt_id":"...","risk_score":0,"events":[]}` |

**Example:**

```bash
curl -X POST http://localhost:8000/api/v1/proctoring/events \
  -H "Content-Type: application/json" \
  -d '{"attempt_id":"a1","type":"tab_switch","timestamp":"2025-01-01T12:00:00Z"}'
```

---

### 8.12 Billing Service (`/api/v1/billing`)

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| GET | `/api/v1/billing/health` | Health check | — | `{"status":"ok","service":"billing-service"}` |
| GET | `/api/v1/billing/plans` | List plans | — | `{"items":[],"total":0}` |
| GET | `/api/v1/billing/subscriptions/{org_id}` | Org subscription | — | `{"org_id":"...","plan":"free"}` |

**Example:**

```bash
curl http://localhost:8000/api/v1/billing/plans
curl http://localhost:8000/api/v1/billing/subscriptions/org-123
```

---

## 9. Gateway Root

| Method | Path | Description | Response |
|--------|------|-------------|----------|
| GET | `/` | Gateway info | `{"service":"AutoForge Gateway","status":"ok","routes":{...}}` |
| GET | `/health` | Connectivity check | `{"status":"ok","service":"gateway"}` |
| GET | `/docs` | Docs index (HTML) | Page with curl examples + links to all service Swagger UIs |

---

## 10. Service Ports (Direct Access)

| Service | Port | Direct URL |
|---------|------|------------|
| Gateway | 8000 | http://localhost:8000 |
| Auth | 8001 | http://localhost:8001 |
| Question | 8002 | http://localhost:8002 |
| Assessment | 8003 | http://localhost:8003 |
| Attempt | 8004 | http://localhost:8004 |
| Judge | 8005 | http://localhost:8005 |
| Reporting | 8006 | http://localhost:8006 |
| Organization | 8007 | http://localhost:8007 |
| Practice | 8008 | http://localhost:8008 |
| Contest | 8009 | http://localhost:8009 |
| Interview | 8010 | http://localhost:8010 |
| Proctoring | 8011 | http://localhost:8011 |
| Billing | 8012 | http://localhost:8012 |

---

## 11. Question Types

| Type | Sub-types |
|------|------------|
| coding | dsa, algorithms, data_structures |
| sql | joins, aggregation |
| mcq | language_fundamentals |
| debug | fix_broken_code |
| project | build_api, fix_ui_bug |
| system_design | architecture_answer |

---

## 12. Authentication (Planned)

- **Register**: `POST /api/v1/auth/register`
- **Login**: `POST /api/v1/auth/login` → returns JWT
- **Protected routes**: `Authorization: Bearer <token>`

---

## 13. Status

Most endpoints return **WIP** (work in progress) placeholders. The microservices skeleton is in place; business logic and persistence will be implemented incrementally.

---

## 14. Troubleshooting

**Nothing returns / connection refused?**

1. Ensure all services are running: `make dev-local` (wait for all to start)
2. Test gateway: `curl http://localhost:8000/health`
3. Test a service: `curl http://localhost:8000/api/v1/auth/health`
4. If 502 Bad Gateway: backend service may not be running — check terminal for errors
5. Direct access (bypass gateway): `curl http://localhost:8001/api/v1/auth/health` (auth on 8001)
