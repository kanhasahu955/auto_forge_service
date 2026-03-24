# Auto Forge — Complete Application Guide

**Organization Service • Architecture • Workflow • Real-World Flow**

---

## Table of Contents

1. [Overview & How It Starts](#1-overview--how-it-starts)
2. [System Architecture](#2-system-architecture)
3. [Organization Flow (8 Steps)](#3-organization-flow-8-steps)
4. [Real-World User Journey](#4-real-world-user-journey)
5. [Data Model & Database](#5-data-model--database)
6. [Modular & Scalable Design](#6-modular--scalable-design)

---

## 1. Overview & How It Starts

**Auto Forge** is an assessment and recruitment platform. The **Organization Service** manages companies, teams, assessments, and evaluation reports.

### Where It All Begins

1. A **company** creates an account (organization signup).
2. They invite **team members** (Owner, Admin, Recruiter, Interviewer).
3. **Recruiters** create assessments (e.g., "Backend Developer Test").
4. They add **questions** (Coding, MCQ, SQL).
5. They invite **candidates** by email.
6. Candidates receive a link, take the test with a timer.
7. Results are **auto-evaluated**.
8. Recruiter sees **scores and rankings** in a report.

### Personas

| Persona | Role |
|---------|------|
| **Company Admin** | Creates org, invites team, manages roles |
| **Recruiter** | Creates assessments, adds questions, invites candidates |
| **Candidate** | Receives invite, takes test, gets report |

---

## 2. System Architecture

```mermaid
flowchart TB
    subgraph Clients
        A[Browser / Mobile]
    end

    subgraph Gateway
        B[API Gateway :8000]
    end

    subgraph Services
        C[Auth Service :8001]
        D[Organization Service :8007]
        E[Question Service :8002]
    end

    subgraph Data
        F[(MySQL)]
        G[(Redis)]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    C --> G
    D --> F
    D --> G
    E --> F
```

### Components

| Component | Technology | Role |
|-----------|------------|------|
| Organization Service | FastAPI | REST + GraphQL for orgs, assessments, attempts |
| Auth Service | FastAPI | Users, JWT, RBAC |
| Database | MySQL | Organizations, members, questions, attempts |
| Cache | Redis | Sessions, rate limiting |

---

## 3. Organization Flow (8 Steps)

```mermaid
flowchart LR
    A[1. Org Signup] --> B[2. Invite Team]
    B --> C[3. Create Assessment]
    C --> D[4. Add Questions]
    D --> E[5. Invite Candidates]
    E --> F[6. Start Attempt]
    F --> G[7. Auto Evaluation]
    G --> H[8. Report]
```

| Step | Action | REST | GraphQL |
|------|--------|------|---------|
| 1 | Organization signup | `POST /` | `createOrganization` |
| 2 | Invite team (Owner, Admin, Recruiter, Interviewer) | `POST /{org_id}/invitations` | `inviteMember` |
| 3 | Create assessment | `POST /{org_id}/assessments` | `createAssessment` |
| 4 | Add questions (Coding, MCQ, SQL) | `POST /.../questions` | `addQuestion` |
| 5 | Invite candidates | `POST /.../invitations` | `inviteCandidate` |
| 6 | Start attempt (timer) | `POST /.../attempts` | `startAttempt` |
| 7 | Submit & evaluate | `POST .../submissions`, `PATCH .../submit` | — |
| 8 | Report (scores, rankings) | `GET .../result` | `attemptResult` |

---

## 4. Real-World User Journey

### Timeline: What Happens Where

| Phase | Who | Action | Service / Endpoint |
|-------|-----|--------|-------------------|
| Day 1 | Company | Sign up, create org | Organization: `POST /` |
| Day 1 | Company | Invite recruiter@company.com | `POST /{org_id}/invitations` |
| Day 2 | Recruiter | Accept invite, log in | Auth: Login |
| Day 2 | Recruiter | Create "Backend Developer Test" | `POST /{org_id}/assessments` |
| Day 2 | Recruiter | Add 5 Coding, 3 MCQ, 2 SQL questions | `POST /.../questions` |
| Day 3 | Recruiter | Invite 10 candidates by email | `POST /.../invitations` |
| Day 4 | Candidate | Click email link, start test | `POST /.../attempts` |
| Day 4 | Candidate | Submit answers, timer ends | `PATCH .../submit` |
| Day 4 | System | Auto-evaluation | Judge/Question service |
| Day 5 | Recruiter | View scores, rankings, shortlist | `GET .../result` |

---

## 5. Data Model & Database

```mermaid
erDiagram
    Organization ||--o{ OrganizationMember : has
    Organization ||--o{ MemberInvitation : has
    Organization ||--o{ Assessment : has
    Organization ||--o{ Activity : has
    Assessment ||--o{ Question : contains
    Assessment ||--o{ CandidateInvitation : has
    Assessment ||--o{ TestAttempt : has
    TestAttempt ||--o{ QuestionSubmission : has
    TestAttempt ||--o| AttemptResult : produces
    Question ||--o{ QuestionSubmission : answered_by

    Organization {
        bigint id PK
        string name
        string slug
        enum type
        enum status
    }

    Assessment {
        bigint id PK
        bigint organization_id FK
        string name
        int duration_minutes
    }

    Question {
        bigint id PK
        bigint assessment_id FK
        enum type
        string content
    }
```

---

## 6. Modular & Scalable Design

### Modularity

- **Separate services** — Auth, Organization, Question, Judge deploy independently
- **REST + GraphQL** — Clients choose preferred API
- **Clear boundaries** — Organization owns org data; Auth owns users

### Scalability

- **Stateless API** — Horizontal scaling with multiple workers
- **Connection pooling** — MySQL pool, Redis reuse
- **Async I/O** — Non-blocking for high concurrency

### Scaling Diagram

```mermaid
flowchart TB
    subgraph Load Balancer
        LB[Load Balancer]
    end

    subgraph Org Service
        O1[Instance 1]
        O2[Instance 2]
        O3[Instance N]
    end

    subgraph Data
        DB[(MySQL Primary)]
        REPLICA[(Read Replica)]
        R[(Redis Cluster)]
    end

    LB --> O1
    LB --> O2
    LB --> O3
    O1 --> DB
    O2 --> DB
    O3 --> DB
    O1 --> R
    O2 --> R
    O3 --> R
```

---

## PDF Export

**Option 1 — From HTML (recommended):**

1. Open `docs/APPLICATION_GUIDE.html` in Chrome or Firefox
2. Press `Ctrl+P` (or `Cmd+P` on Mac)
3. Choose **Save as PDF**
4. Save

**Option 2 — From Markdown:**

Use [Mermaid Live Editor](https://mermaid.live) to render diagrams, then combine with this markdown in a tool like Pandoc or Notion.

---

## Images

Diagrams are in `docs/assets/`:

- `architecture-overview.png` — System architecture
- `organization-flow-8-steps.png` — 8-step workflow
- `real-world-user-journey.png` — User personas & journey
- `database-erd.png` — Entity relationships
- `scalability-architecture.png` — Scaling design

If missing, they are generated in `.cursor/projects/.../assets/` — copy from there to `docs/assets/`.
