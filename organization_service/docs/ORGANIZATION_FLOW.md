# Organization Flow — Step-by-Step Guide

8-step flow from organization signup to candidate reports.

---

## Overview

| Step | Action | REST | GraphQL |
|------|--------|------|---------|
| 1 | Organization signup | `POST /` | `createOrganization` |
| 2 | Invite team members | `POST /{org_id}/invitations` | `inviteMember` |
| 3 | Create assessment | `POST /{org_id}/assessments` | `createAssessment` |
| 4 | Add questions | `POST /{org_id}/assessments/{id}/questions` | `addQuestion` |
| 5 | Invite candidates | `POST /{org_id}/assessments/{id}/invitations` | `inviteCandidate` |
| 6 | Start attempt | `POST /{org_id}/assessments/{id}/attempts` | `startAttempt` |
| 7 | Submit & evaluate | `POST .../submissions`, `PATCH .../submit` | (REST only) |
| 8 | Report | `GET .../attempts/{id}/result` | `attemptResult` |

---

## Step 1: Organization Signup

**REST**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corp",
    "slug": "acme-corp",
    "type": "COMPANY",
    "status": "ACTIVE"
  }'
```

**GraphQL**

```graphql
mutation {
  createOrganization(input: {
    name: "Acme Corp"
    slug: "acme-corp"
    type: COMPANY
    status: ACTIVE
  }) {
    id
    name
    slug
    type
    status
  }
}
```

**Types:** `INDIVIDUAL`, `INSTITUTE`, `COLLEGE`, `COMPANY`

---

## Step 2: Invite Team Members

**Roles:** `OWNER`, `ADMIN`, `RECRUITER`, `INTERVIEWER`

**REST**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/1/invitations \
  -H "Content-Type: application/json" \
  -d '{
    "email": "recruiter@example.com",
    "role": "RECRUITER"
  }'
```

Response includes `token` for invite link: `/invite?token=<token>`

**GraphQL**

```graphql
mutation {
  inviteMember(input: {
    organizationId: 1
    email: "recruiter@example.com"
    role: RECRUITER
  }) {
    id
    email
    token
    expiresAt
  }
}
```

---

## Step 3: Create Assessment

**REST**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/1/assessments \
  -H "Content-Type: application/json" \
  -d '{
    "organization_id": 1,
    "name": "Backend Developer Test",
    "slug": "backend-dev-test",
    "description": "Technical assessment for backend role",
    "duration_minutes": 60,
    "status": "DRAFT"
  }'
```

**GraphQL**

```graphql
mutation {
  createAssessment(input: {
    organizationId: 1
    name: "Backend Developer Test"
    slug: "backend-dev-test"
    description: "Technical assessment for backend role"
    durationMinutes: 60
    status: "DRAFT"
  }) {
    id
    name
    slug
    durationMinutes
    status
  }
}
```

---

## Step 4: Add Questions

**Types:** `CODING`, `MCQ`, `SQL`

**REST — Coding**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/1/assessments/1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "assessment_id": 1,
    "type": "CODING",
    "title": "Reverse a string",
    "content": "Write a function to reverse a string in Python.",
    "correct_answer": "expected_output",
    "sort_order": 0,
    "max_score": 10
  }'
```

**REST — MCQ**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/1/assessments/1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "assessment_id": 1,
    "type": "MCQ",
    "title": "What is Python?",
    "content": "Select the correct answer.",
    "options": {"a": "Snake", "b": "Language", "c": "Both"},
    "correct_answer": "b",
    "sort_order": 1,
    "max_score": 5
  }'
```

**GraphQL**

```graphql
mutation {
  addQuestion(input: {
    assessmentId: 1
    type: CODING
    title: "Reverse a string"
    content: "Write a function to reverse a string in Python."
    correctAnswer: "expected_output"
    sortOrder: 0
    maxScore: 10
  }) {
    id
    type
    title
    maxScore
  }
}
```

---

## Step 5: Invite Candidates

**REST**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/1/assessments/1/invitations \
  -H "Content-Type: application/json" \
  -d '{"email": "candidate@example.com"}'
```

Response includes `token` for assessment link: `/assessment/1/attempt?token=<token>`

**GraphQL**

```graphql
mutation {
  inviteCandidate(input: {
    assessmentId: 1
    email: "candidate@example.com"
  }) {
    id
    email
    token
    expiresAt
    status
  }
}
```

---

## Step 6: Start Attempt

**REST**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/1/assessments/1/attempts \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_email": "candidate@example.com"
  }'
```

**GraphQL**

```graphql
mutation {
  startAttempt(input: {
    assessmentId: 1
    candidateEmail: "candidate@example.com"
  }) {
    id
    assessmentId
    candidateEmail
    startedAt
    status
  }
}
```

---

## Step 7: Submit Answers & Attempt

**Submit answer (per question)**

```bash
curl -X POST http://localhost:8007/api/v1/organizations/1/assessments/1/attempts/1/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "question_id": 1,
    "answer": "def reverse(s): return s[::-1]"
  }'
```

**Submit attempt (final)**

```bash
curl -X PATCH "http://localhost:8007/api/v1/organizations/1/assessments/1/attempts/1/submit"
```

---

## Step 8: Report

**REST**

```bash
curl "http://localhost:8007/api/v1/organizations/1/assessments/1/attempts/1/result"
```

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

**GraphQL**

```graphql
query {
  attemptResult(attemptId: 1) {
    totalScore
    maxScore
    percentage
    rank
  }
}
```

---

## Full Flow Example (cURL)

```bash
# 1. Create org
ORG=$(curl -s -X POST http://localhost:8007/api/v1/organizations/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Acme","slug":"acme","type":"COMPANY","status":"ACTIVE"}')
ORG_ID=$(echo $ORG | jq -r '.id')

# 2. Invite member
curl -X POST "http://localhost:8007/api/v1/organizations/$ORG_ID/invitations" \
  -H "Content-Type: application/json" \
  -d '{"email":"recruiter@acme.com","role":"RECRUITER"}'

# 3. Create assessment
ASSESSMENT=$(curl -s -X POST "http://localhost:8007/api/v1/organizations/$ORG_ID/assessments" \
  -H "Content-Type: application/json" \
  -d "{\"organization_id\":$ORG_ID,\"name\":\"Backend Test\",\"slug\":\"backend-test\",\"duration_minutes\":60}")
ASSESSMENT_ID=$(echo $ASSESSMENT | jq -r '.id')

# 4. Add question
curl -X POST "http://localhost:8007/api/v1/organizations/$ORG_ID/assessments/$ASSESSMENT_ID/questions" \
  -H "Content-Type: application/json" \
  -d "{\"assessment_id\":$ASSESSMENT_ID,\"type\":\"CODING\",\"title\":\"Reverse string\",\"content\":\"Reverse a string\",\"max_score\":10}"

# 5. Invite candidate
curl -X POST "http://localhost:8007/api/v1/organizations/$ORG_ID/assessments/$ASSESSMENT_ID/invitations" \
  -H "Content-Type: application/json" \
  -d '{"email":"candidate@example.com"}'

# 6. Start attempt
ATTEMPT=$(curl -s -X POST "http://localhost:8007/api/v1/organizations/$ORG_ID/assessments/$ASSESSMENT_ID/attempts" \
  -H "Content-Type: application/json" \
  -d '{"candidate_email":"candidate@example.com"}')
ATTEMPT_ID=$(echo $ATTEMPT | jq -r '.id')

# 7. Submit answer
curl -X POST "http://localhost:8007/api/v1/organizations/$ORG_ID/assessments/$ASSESSMENT_ID/attempts/$ATTEMPT_ID/submissions" \
  -H "Content-Type: application/json" \
  -d '{"question_id":1,"answer":"def rev(s): return s[::-1]"}'

# 8. Submit attempt
curl -X PATCH "http://localhost:8007/api/v1/organizations/$ORG_ID/assessments/$ASSESSMENT_ID/attempts/$ATTEMPT_ID/submit"

# 9. Get result (after evaluation)
curl "http://localhost:8007/api/v1/organizations/$ORG_ID/assessments/$ASSESSMENT_ID/attempts/$ATTEMPT_ID/result"
```
