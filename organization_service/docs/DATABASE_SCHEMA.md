# Organization Service — Database Schema

Tables, columns, and relationships.

---

## Overview

All tables use `utf8mb4` and `BIGINT` for primary keys unless noted. Timestamps use timezone-aware `DATETIME`.

---

## Tables

### `organizations`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| name | VARCHAR(150) | NOT NULL | |
| slug | VARCHAR(150) | UNIQUE, NOT NULL, INDEX | |
| type | ENUM | NOT NULL | INDIVIDUAL, INSTITUTE, COLLEGE, COMPANY |
| status | ENUM | NOT NULL | ACTIVE, INACTIVE, SUSPENDED |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `organization_members`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| organization_id | BIGINT | FK → organizations, ON DELETE CASCADE | |
| user_id | VARCHAR(36) | NULL, INDEX | Auth service user UUID |
| role | ENUM | NOT NULL | OWNER, ADMIN, RECRUITER, INTERVIEWER |
| invited_email | VARCHAR(255) | NULL, INDEX | For pending invites |
| invited_at | DATETIME(TZ) | NULL | |
| accepted_at | DATETIME(TZ) | NULL | |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `member_invitations`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| organization_id | BIGINT | FK → organizations, ON DELETE CASCADE | |
| email | VARCHAR(255) | NOT NULL, INDEX | |
| role | ENUM | NOT NULL | OWNER, ADMIN, RECRUITER, INTERVIEWER |
| token | VARCHAR(64) | UNIQUE, NOT NULL, INDEX | Invitation link token |
| invited_by_id | BIGINT | FK → organization_members, ON DELETE SET NULL | |
| invited_at | DATETIME(TZ) | NOT NULL | |
| expires_at | DATETIME(TZ) | NOT NULL | |
| status | ENUM | NOT NULL, INDEX | PENDING, ACCEPTED, EXPIRED, REVOKED |
| accepted_at | DATETIME(TZ) | NULL | |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `activities`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| organization_id | BIGINT | FK → organizations, ON DELETE CASCADE | |
| type | ENUM | NOT NULL, INDEX | PRACTICE, ASSESSMENT, INTERVIEW, CONTEST |
| name | VARCHAR(255) | NOT NULL | |
| slug | VARCHAR(255) | NOT NULL, INDEX | |
| status | ENUM | NOT NULL | ACTIVE, INACTIVE, DRAFT |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `assessments`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| organization_id | BIGINT | FK → organizations, ON DELETE CASCADE | |
| name | VARCHAR(255) | NOT NULL | |
| slug | VARCHAR(255) | NOT NULL, INDEX | |
| description | TEXT | NULL | |
| duration_minutes | INT | DEFAULT 60 | |
| status | VARCHAR(32) | DEFAULT 'DRAFT', INDEX | |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `questions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| assessment_id | BIGINT | FK → assessments, ON DELETE CASCADE | |
| type | ENUM | NOT NULL, INDEX | CODING, MCQ, SQL |
| title | VARCHAR(255) | NOT NULL | |
| content | TEXT | NOT NULL | Problem statement |
| options | JSON | NULL | MCQ options |
| correct_answer | TEXT | NULL | Expected answer / output |
| metadata | JSON | NULL | Test cases, constraints |
| sort_order | INT | DEFAULT 0 | |
| max_score | INT | DEFAULT 10 | |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `candidate_invitations`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| assessment_id | BIGINT | FK → assessments, ON DELETE CASCADE | |
| email | VARCHAR(255) | NOT NULL, INDEX | |
| token | VARCHAR(64) | UNIQUE, NOT NULL, INDEX | Invite link token |
| invited_at | DATETIME(TZ) | NOT NULL | |
| expires_at | DATETIME(TZ) | NOT NULL | |
| status | ENUM | NOT NULL, INDEX | PENDING, ACCEPTED, EXPIRED |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `test_attempts`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| assessment_id | BIGINT | FK → assessments, ON DELETE CASCADE | |
| candidate_email | VARCHAR(255) | NOT NULL, INDEX | |
| user_id | VARCHAR(36) | NULL, INDEX | If candidate logged in |
| candidate_invitation_id | BIGINT | FK → candidate_invitations, ON DELETE SET NULL | |
| started_at | DATETIME(TZ) | NOT NULL | |
| ended_at | DATETIME(TZ) | NULL | |
| status | ENUM | NOT NULL, INDEX | NOT_STARTED, IN_PROGRESS, SUBMITTED, EVALUATING, EVALUATED |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `question_submissions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| attempt_id | BIGINT | FK → test_attempts, ON DELETE CASCADE | |
| question_id | BIGINT | FK → questions, ON DELETE CASCADE | |
| answer | TEXT | NULL | Code, selected option, or SQL |
| submitted_at | DATETIME(TZ) | NULL | |
| evaluated_at | DATETIME(TZ) | NULL | |
| score | INT | NULL | |
| feedback | TEXT | NULL | |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

### `attempt_results`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | |
| attempt_id | BIGINT | FK → test_attempts, UNIQUE, ON DELETE CASCADE | |
| total_score | INT | DEFAULT 0 | |
| max_score | INT | DEFAULT 0 | |
| percentage | FLOAT | DEFAULT 0.0 | |
| rank | INT | NULL | Among attempts for same assessment |
| created_at | DATETIME(TZ) | NOT NULL | |
| updated_at | DATETIME(TZ) | NOT NULL | |

---

## Entity Relationship Diagram (text)

```
organizations 1───* organization_members
organizations 1───* member_invitations
organizations 1───* activities
organizations 1───* assessments
assessments 1───* questions
assessments 1───* candidate_invitations
assessments 1───* test_attempts
test_attempts 1───* question_submissions
questions 1───* question_submissions
test_attempts 1───1 attempt_results
```

---

## Indexes

Indexes exist on:

- `organizations.slug` (unique)
- `organization_members.organization_id`, `user_id`, `invited_email`
- `member_invitations.organization_id`, `email`, `token`, `status`
- `assessments.organization_id`, `slug`, `status`
- `questions.assessment_id`, `type`
- `candidate_invitations.assessment_id`, `email`, `token`, `status`
- `test_attempts.assessment_id`, `candidate_email`, `user_id`, `status`
- `question_submissions.attempt_id`, `question_id`
- `attempt_results.attempt_id` (unique)
