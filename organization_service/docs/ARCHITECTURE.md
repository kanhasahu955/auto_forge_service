# Organization Service — Architecture

Design, components, and data flow.

---

## Overview

The Organization Service is a FastAPI microservice that manages organizations, team structure, assessments, questions, candidate invitations, and evaluation results. It exposes both REST and GraphQL APIs.

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Organization Service                         │
├─────────────────────────────────────────────────────────────────┤
│  REST API              │  GraphQL API                           │
│  /api/v1/organizations │  /api/v1/organizations/graphql         │
├─────────────────────────┴───────────────────────────────────────┤
│  Middlewares: Trace ID, Request Log, Exception Handler, CORS     │
├─────────────────────────────────────────────────────────────────┤
│  Core: Config, Database (MySQL), Redis, Logging                 │
├─────────────────────────────────────────────────────────────────┤
│  Models → SQLAlchemy (async)                                     │
│  Schemas → Pydantic v2                                           │
│  GraphQL → Strawberry                                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Components

### Core (`app/core/`)

| Module | Responsibility |
|--------|----------------|
| `config.py` | Load `ORG_*` env vars, DB URL, Redis URL, CORS, logging |
| `database.py` | Async MySQL engine, session factory, `init_db`, `get_session` |
| `redis_client.py` | Redis connection, health check |
| `logging_config.py` | Structlog, IST, 12-hour format |

### Models (`app/models/`)

| Model | Purpose |
|-------|---------|
| `Organization` | Tenant/org with type (INDIVIDUAL, INSTITUTE, COLLEGE, COMPANY) |
| `OrganizationMember` | Team member with role (Owner, Admin, Recruiter, Interviewer) |
| `MemberInvitation` | Invite team members by email before signup |
| `Activity` | High-level activity (Practice, Assessment, Interview, Contest) |
| `Assessment` | Assessment/test linked to org |
| `Question` | Coding, MCQ, SQL questions per assessment |
| `CandidateInvitation` | Invite candidates by email for assessment |
| `TestAttempt` | Candidate attempt with timer |
| `QuestionSubmission` | Answer per question per attempt |
| `AttemptResult` | Report: scores, percentage, rank |

### Routes

| Router | Path prefix | Description |
|--------|-------------|-------------|
| Main | `/api/v1/organizations` | Health, organizations, activities |
| Org Flow | (same) | Members, assessments, questions, invitations, attempts |

---

## Organization Flow (8 Steps)

```
1. Org Signup        →  POST /                  (Create organization)
2. Invite Team       →  POST /{id}/invitations (Email invite, role)
3. Create Assessment →  POST /{id}/assessments
4. Add Questions     →  POST /{id}/assessments/{a}/questions
5. Invite Candidates →  POST /{id}/assessments/{a}/invitations
6. Start Attempt     →  POST /{id}/assessments/{a}/attempts
7. Submit & Evaluate →  POST .../submissions, PATCH .../submit
8. Report            →  GET .../attempts/{id}/result
```

---

## Data Model Relationships

```
Organization
├── OrganizationMember[]
├── MemberInvitation[]
├── Activity[]
└── Assessment[]
    ├── Question[]
    ├── CandidateInvitation[]
    └── TestAttempt[]
        ├── QuestionSubmission[]  (per Question)
        └── AttemptResult (1:1)
```

---

## Enums

| Enum | Values |
|------|--------|
| `OrgType` | INDIVIDUAL, INSTITUTE, COLLEGE, COMPANY |
| `OrgStatus` | ACTIVE, INACTIVE, SUSPENDED |
| `ActivityType` | PRACTICE, ASSESSMENT, INTERVIEW, CONTEST |
| `ActivityStatus` | ACTIVE, INACTIVE, DRAFT |
| `MemberRole` | OWNER, ADMIN, RECRUITER, INTERVIEWER |
| `InvitationStatus` | PENDING, ACCEPTED, EXPIRED, REVOKED |
| `QuestionType` | CODING, MCQ, SQL |
| `AttemptStatus` | NOT_STARTED, IN_PROGRESS, SUBMITTED, EVALUATING, EVALUATED |

---

## GraphQL Structure

- **Folder:** `app/graphql/` — `.graphql` SDL files (schema, examples)
- **Config:** `app/graphql_config/` — Types, queries, mutations, context, router

GraphQL uses the same DB session as REST via `GraphQLSessionMiddleware`.

---

## External Dependencies

- **Auth Service:** References `user_id` (UUID) for members; no direct DB link
- **MySQL:** Shared `auto_forge` database with auth
- **Redis:** Optional; used for caching/sessions if configured
