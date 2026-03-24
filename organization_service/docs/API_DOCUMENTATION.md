# Organization Service — API Documentation

Complete REST and GraphQL reference.

**Base URL:** `http://localhost:8007`  
**API prefix:** `/api/v1/organizations`  
**GraphQL:** `http://localhost:8007/api/v1/organizations/graphql`

---

## Table of Contents

1. [Health](#health)
2. [Organizations](#organizations)
3. [Activities](#activities)
4. [Organization Flow — Members & Invitations](#organization-flow--members--invitations)
5. [Organization Flow — Assessments & Questions](#organization-flow--assessments--questions)
6. [Organization Flow — Candidates & Attempts](#organization-flow--candidates--attempts)
7. [GraphQL](#graphql)
8. [Error Responses](#error-responses)
9. [Quick Reference](#quick-reference)

---

## Health

### GET `/health`

Health check. No auth required.

**Response**

```json
{
  "status": "ok",
  "service": "organization-service"
}
```

**cURL**

```bash
curl http://localhost:8007/api/v1/organizations/health
```

---

### GET `/status`

Connection status for database and Redis.

**Response**

```json
{
  "service": "organization-service",
  "database": { "status": "connected", "message": null },
  "redis": { "status": "connected", "message": null }
}
```

**cURL**

```bash
curl http://localhost:8007/api/v1/organizations/status
```

---

## Organizations

**Model:** `id`, `name`, `slug` (unique), `type`, `status`, `created_at`, `updated_at`

**Types:** `INDIVIDUAL`, `INSTITUTE`, `COLLEGE`, `COMPANY`  
**Status:** `ACTIVE`, `INACTIVE`, `SUSPENDED`

### GET `/`

List organizations (paginated).

**Query params**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `limit` | int | 20 | 1–100 |
| `offset` | int | 0 | Pagination offset |

**Response**

```json
{
  "items": [
    {
      "id": 1,
      "name": "Acme Corp",
      "slug": "acme-corp",
      "type": "COMPANY",
      "status": "ACTIVE",
      "created_at": "2025-03-21T10:00:00Z",
      "updated_at": "2025-03-21T10:00:00Z"
    }
  ],
  "total": 1
}
```

---

### GET `/{org_id}`

Get organization by ID.

---

### GET `/by-slug/{slug}`

Get organization by slug.

---

### POST `/`

Create organization.

**Body**

```json
{
  "name": "Acme Corp",
  "slug": "acme-corp",
  "type": "COMPANY",
  "status": "ACTIVE"
}
```

**cURL**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Acme Corp","slug":"acme-corp","type":"COMPANY","status":"ACTIVE"}'
```

---

### PATCH `/{org_id}`

Update organization (partial). Send only changed fields.

**Body**

```json
{
  "name": "Acme Inc",
  "status": "INACTIVE"
}
```

---

### DELETE `/{org_id}`

Delete organization. Cascades to activities, assessments, members, etc.

**Response**

```json
{ "deleted": true, "id": 1 }
```

---

## Activities

**Model:** `id`, `organization_id`, `type`, `name`, `slug`, `status`, `created_at`, `updated_at`

**Types:** `PRACTICE`, `ASSESSMENT`, `INTERVIEW`, `CONTEST`  
**Status:** `ACTIVE`, `INACTIVE`, `DRAFT`

### GET `/{org_id}/activities`

List activities for an organization.

**Query params:** `type`, `limit`, `offset`

**Response**

```json
{
  "items": [
    {
      "id": 1,
      "organization_id": 1,
      "type": "PRACTICE",
      "name": "Python Basics",
      "slug": "python-basics",
      "status": "ACTIVE",
      "created_at": "2025-03-21T10:00:00Z",
      "updated_at": "2025-03-21T10:00:00Z"
    }
  ],
  "total": 1
}
```

---

### GET `/{org_id}/activities/{activity_id}`

Get activity by ID.

---

### POST `/{org_id}/activities`

Create activity.

**Body**

```json
{
  "organization_id": 1,
  "type": "PRACTICE",
  "name": "Python Basics",
  "slug": "python-basics",
  "status": "ACTIVE"
}
```

---

### PATCH `/{org_id}/activities/{activity_id}`

Update activity (partial).

---

### DELETE `/{org_id}/activities/{activity_id}`

Delete activity.

---

## Organization Flow — Members & Invitations

### GET `/{org_id}/members`

List organization members.

**Response**

```json
{
  "items": [
    {
      "id": 1,
      "organization_id": 1,
      "user_id": "uuid",
      "role": "RECRUITER",
      "invited_email": null,
      "invited_at": null,
      "accepted_at": null,
      "created_at": "2025-03-21T10:00:00Z",
      "updated_at": "2025-03-21T10:00:00Z"
    }
  ],
  "total": 1
}
```

---

### POST `/{org_id}/members`

Add member directly (e.g. if user already exists).

**Body**

```json
{
  "organization_id": 1,
  "user_id": "uuid-from-auth-service",
  "role": "RECRUITER"
}
```

---

### GET `/{org_id}/invitations`

List member invitations.

**Query params:** `status` (`PENDING`, `ACCEPTED`, `EXPIRED`, `REVOKED`)

**Response**

```json
{
  "items": [
    {
      "id": 1,
      "organization_id": 1,
      "email": "recruiter@example.com",
      "role": "RECRUITER",
      "token": "abc123...",
      "invited_at": "2025-03-21T10:00:00Z",
      "expires_at": "2025-03-28T10:00:00Z",
      "status": "PENDING",
      "accepted_at": null,
      "created_at": "2025-03-21T10:00:00Z"
    }
  ]
}
```

---

### POST `/{org_id}/invitations`

Invite team member by email.

**Body**

```json
{
  "email": "recruiter@example.com",
  "role": "RECRUITER"
}
```

**Roles:** `OWNER`, `ADMIN`, `RECRUITER`, `INTERVIEWER`

**Response:** Includes `token` for invite link.

---

## Organization Flow — Assessments & Questions

### GET `/{org_id}/assessments`

List assessments.

**Query params:** `limit`, `offset`

---

### POST `/{org_id}/assessments`

Create assessment.

**Body**

```json
{
  "organization_id": 1,
  "name": "Backend Developer Test",
  "slug": "backend-dev-test",
  "description": "Technical assessment",
  "duration_minutes": 60,
  "status": "DRAFT"
}
```

---

### GET `/{org_id}/assessments/{assessment_id}`

Get assessment by ID.

---

### PATCH `/{org_id}/assessments/{assessment_id}`

Update assessment (partial).

---

### DELETE `/{org_id}/assessments/{assessment_id}`

Delete assessment.

---

### GET `/{org_id}/assessments/{assessment_id}/questions`

List questions for assessment (ordered by `sort_order`).

**Response**

```json
{
  "items": [
    {
      "id": 1,
      "assessment_id": 1,
      "type": "CODING",
      "title": "Reverse a string",
      "content": "Write a function...",
      "options": null,
      "correct_answer": "expected_output",
      "sort_order": 0,
      "max_score": 10,
      "created_at": "2025-03-21T10:00:00Z",
      "updated_at": "2025-03-21T10:00:00Z"
    }
  ]
}
```

---

### POST `/{org_id}/assessments/{assessment_id}/questions`

Add question.

**Body — Coding**

```json
{
  "assessment_id": 1,
  "type": "CODING",
  "title": "Reverse a string",
  "content": "Write a function to reverse a string in Python.",
  "correct_answer": "expected_output",
  "sort_order": 0,
  "max_score": 10
}
```

**Body — MCQ**

```json
{
  "assessment_id": 1,
  "type": "MCQ",
  "title": "What is Python?",
  "content": "Select the correct answer.",
  "options": {"a": "Snake", "b": "Language", "c": "Both"},
  "correct_answer": "b",
  "sort_order": 1,
  "max_score": 5
}
```

**Types:** `CODING`, `MCQ`, `SQL`

---

### GET `/{org_id}/assessments/{assessment_id}/questions/{question_id}`

Get question by ID.

---

## Organization Flow — Candidates & Attempts

### GET `/{org_id}/assessments/{assessment_id}/invitations`

List candidate invitations.

---

### POST `/{org_id}/assessments/{assessment_id}/invitations`

Invite candidate by email.

**Body**

```json
{
  "email": "candidate@example.com"
}
```

**Response:** Includes `token` for assessment link.

---

### GET `/{org_id}/assessments/{assessment_id}/attempts`

List test attempts.

---

### POST `/{org_id}/assessments/{assessment_id}/attempts`

Start attempt.

**Body**

```json
{
  "candidate_email": "candidate@example.com",
  "user_id": null
}
```

---

### GET `/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}`

Get attempt by ID.

---

### PATCH `/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/submit`

Submit attempt (marks as submitted, sets `ended_at`).

**Response**

```json
{
  "id": 1,
  "assessment_id": 1,
  "candidate_email": "candidate@example.com",
  "started_at": "2025-03-21T10:00:00Z",
  "ended_at": "2025-03-21T11:00:00Z",
  "status": "SUBMITTED",
  "created_at": "2025-03-21T10:00:00Z",
  "updated_at": "2025-03-21T11:00:00Z"
}
```

---

### GET `/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/submissions`

List question submissions for attempt.

---

### POST `/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/submissions`

Submit answer for a question.

**Body**

```json
{
  "question_id": 1,
  "answer": "def reverse(s): return s[::-1]"
}
```

---

### GET `/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/result`

Get attempt result (report).

**Response**

```json
{
  "id": 1,
  "attempt_id": 1,
  "total_score": 15,
  "max_score": 20,
  "percentage": 75.0,
  "rank": 2,
  "created_at": "2025-03-21T12:00:00Z"
}
```

---

## GraphQL

**Endpoint:** `POST /api/v1/organizations/graphql`  
**Playground:** `GET /api/v1/organizations/graphql`

### Queries

| Field | Args | Description |
|-------|------|-------------|
| `health` | — | Health check |
| `organizations` | `limit`, `offset` | List organizations |
| `organization` | `id`, `slug` | Get by id or slug |
| `activities` | `organizationId`, `type`, `limit`, `offset` | List activities |
| `activity` | `id` | Get activity |
| `organizationMembers` | `organizationId` | List members |
| `memberInvitations` | `organizationId` | List member invites |
| `assessments` | `organizationId` | List assessments |
| `assessment` | `id` | Get assessment |
| `questions` | `assessmentId` | List questions |
| `candidateInvitations` | `assessmentId` | List candidate invites |
| `testAttempts` | `assessmentId` | List attempts |
| `attemptResult` | `attemptId` | Get report |

### Mutations

| Field | Args | Description |
|-------|------|-------------|
| `createOrganization` | `input` | Create org |
| `updateOrganization` | `id`, `input` | Update org |
| `createActivity` | `input` | Create activity |
| `updateActivity` | `id`, `input` | Update activity |
| `addMember` | `organizationId`, `userId`, `role` | Add member |
| `inviteMember` | `input` | Invite by email |
| `createAssessment` | `input` | Create assessment |
| `addQuestion` | `input` | Add question |
| `inviteCandidate` | `input` | Invite candidate |
| `startAttempt` | `input` | Start attempt |

### Example

```graphql
query {
  organizations(limit: 10) {
    items { id name slug type status }
    total
  }
  assessments(organizationId: 1) {
    id name slug status
  }
}

mutation {
  createOrganization(input: {
    name: "Acme Corp"
    slug: "acme-corp"
    type: COMPANY
    status: ACTIVE
  }) { id name slug }
}
```

More examples: [app/graphql/examples.graphql](../app/graphql/examples.graphql)

---

## Error Responses

Standard format:

```json
{
  "success": false,
  "message": "Error message",
  "code": "ERROR_CODE",
  "details": null,
  "trace_id": "uuid"
}
```

HTTP status codes: `400` (Bad Request), `404` (Not Found), `422` (Validation Error), `500` (Server Error).

---

## Quick Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/status` | GET | DB/Redis status |
| `/` | GET, POST | List/create orgs |
| `/by-slug/{slug}` | GET | Org by slug |
| `/{org_id}` | GET, PATCH, DELETE | Org CRUD |
| `/{org_id}/members` | GET, POST | Members |
| `/{org_id}/invitations` | GET, POST | Member invites |
| `/{org_id}/activities` | GET, POST | Activities |
| `/{org_id}/activities/{id}` | GET, PATCH, DELETE | Activity CRUD |
| `/{org_id}/assessments` | GET, POST | Assessments |
| `/{org_id}/assessments/{id}` | GET, PATCH, DELETE | Assessment CRUD |
| `/{org_id}/assessments/{id}/questions` | GET, POST | Questions |
| `/{org_id}/assessments/{id}/questions/{q}` | GET, PATCH | Question CRUD |
| `/{org_id}/assessments/{id}/invitations` | GET, POST | Candidate invites |
| `/{org_id}/assessments/{id}/attempts` | GET, POST | Attempts |
| `.../attempts/{id}/submit` | PATCH | Submit attempt |
| `.../attempts/{id}/submissions` | GET, POST | Submissions |
| `.../attempts/{id}/result` | GET | Report |
| `/graphql` | POST | GraphQL |
