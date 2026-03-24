# Auth & Organization — Complete API Reference

> Request URL, Headers, Request/Response for REST and GraphQL. Excel-ready tables.

**Base URLs:**
- Gateway: `http://localhost:8000`
- Auth direct: `http://localhost:8001`
- Organization direct: `http://localhost:8007`

---

## 1. Auth Service — REST API

| Tag | Method | Request URL | Headers | Request Body | Response 200 | Response Error |
|-----|--------|-------------|---------|---------------|--------------|----------------|
| Health | GET | `/api/v1/auth/health` | — | — | `{"status":"ok","service":"auth-service"}` | — |
| Health | GET | `/api/v1/auth/status` | — | — | `{"service":"auth-service","database":{"status":"connected"},"redis":{"status":"connected"},"websocket":{"status":"enabled"}}` | — |
| Auth | POST | `/api/v1/auth/register` | `Content-Type: application/json` | `{"email":"user@example.com","name":"John Doe","password":"SecurePass123","role":"student"}` | `{"id":"uuid","email":"...","name":"...","tenant_id":null,"role":"student","is_active":true}` | 409 Email exists, 422 Validation |
| Auth | POST | `/api/v1/auth/login` | `Content-Type: application/json` | `{"email":"user@example.com","password":"SecurePass123"}` | `{"access_token":"eyJ...","refresh_token":"eyJ...","token_type":"bearer","expires_in":3600}` | 401 Invalid creds, 429 Rate limit |
| Auth | GET | `/api/v1/auth/me` | `Authorization: Bearer <access_token>` | — | `{"id":"uuid","email":"...","name":"...","role":"student"}` | 401 Unauthorized |
| Auth | POST | `/api/v1/auth/refresh` | `Authorization: Bearer <access_token>` | — | `{"access_token":"...","refresh_token":"...","token_type":"bearer","expires_in":3600}` | 401 Invalid token |
| Auth | POST | `/api/v1/auth/refresh-token` | `Content-Type: application/json` | `{"refresh_token":"eyJ..."}` | `{"access_token":"...","refresh_token":"...","token_type":"bearer","expires_in":3600}` | 401 Invalid refresh |
| Auth | POST | `/api/v1/auth/logout` | — | — | `{"message":"Logged out"}` | — |
| Admin | GET | `/api/v1/auth/admin/users` | `Authorization: Bearer <access_token>` | — | `{"message":"Admin only","user_id":"..."}` | 401, 403 Forbidden |

---

## 2. Auth Service — GraphQL

**Endpoint:** `POST /api/v1/auth/graphql`  
**Headers:** `Content-Type: application/json` (Auth: `Authorization: Bearer <token>` for me, refresh)

| Tag | Operation | Request Body (query/mutation) | Response |
|-----|-----------|------------------------------|----------|
| Query | health | `{"query":"{ health { status service } }"}` | `{"data":{"health":{"status":"ok","service":"auth-service"}}}` |
| Query | me | `{"query":"{ me { id email name role isActive } }"}` | `{"data":{"me":{"id":"...","email":"...","name":"...","role":"student","isActive":true}}}` |
| Mutation | register | `{"query":"mutation { register(input: {email: \"u@ex.com\", password: \"Pass123\", name: \"John\", role: STUDENT}) { id email name } }"}` | `{"data":{"register":{"id":"...","email":"...","name":"..."}}}` |
| Mutation | login | `{"query":"mutation { login(input: {email: \"u@ex.com\", password: \"Pass123\"}) { accessToken refreshToken tokenType expiresIn } }"}` | `{"data":{"login":{"accessToken":"...","refreshToken":"...","tokenType":"bearer","expiresIn":3600}}}` |
| Mutation | refreshToken | `{"query":"mutation { refreshToken(input: {refreshToken: \"eyJ...\"}) { accessToken refreshToken expiresIn } }"}` | `{"data":{"refreshToken":{"accessToken":"...","refreshToken":"...","expiresIn":3600}}}` |
| Mutation | refresh | `{"query":"mutation { refresh { accessToken refreshToken } }"}` | `{"data":{"refresh":{"accessToken":"...","refreshToken":"..."}}}` |

---

## 3. Organization Service — REST API

| Tag | Method | Request URL | Headers | Request Body | Response 200 | Response Error |
|-----|--------|-------------|---------|---------------|--------------|----------------|
| Health | GET | `/api/v1/organizations/health` | — | — | `{"status":"ok","service":"organization-service"}` | — |
| Health | GET | `/api/v1/organizations/status` | — | — | `{"service":"...","database":{"status":"connected"},"redis":{"status":"connected"}}` | — |
| Organizations | GET | `/api/v1/organizations?limit=20&offset=0` | — | — | `{"items":[{...}],"total":0}` | — |
| Organizations | GET | `/api/v1/organizations/by-slug/{slug}` | — | — | `{"id":"...","name":"...","slug":"...","created_at":"..."}` | 404 |
| Organizations | GET | `/api/v1/organizations/{org_id}` | — | — | `{"id":"uuid","name":"...","slug":"...","created_at":"..."}` | 404 |
| Organizations | POST | `/api/v1/organizations` | `Content-Type: application/json` | `{"name":"Acme Corp","slug":"acme-corp"}` | `{"id":"...","name":"...","slug":"...","created_at":"...","updated_at":"..."}` | 422 |
| Organizations | PATCH | `/api/v1/organizations/{org_id}` | `Content-Type: application/json` | `{"name":"New Name","slug":"new-slug"}` | `{"id":"...","name":"...","slug":"..."}` | 404 |
| Organizations | DELETE | `/api/v1/organizations/{org_id}` | — | — | `{"deleted":true,"id":"..."}` | 404 |
| Activities | GET | `/api/v1/organizations/{org_id}/activities?type=ASSESSMENT&limit=20` | — | — | `{"items":[{...}],"total":0}` | — |
| Activities | GET | `/api/v1/organizations/{org_id}/activities/{activity_id}` | — | — | `{"id":1,"organization_id":"...","type":"ASSESSMENT","name":"...","slug":"..."}` | 404 |
| Activities | POST | `/api/v1/organizations/{org_id}/activities` | `Content-Type: application/json` | `{"organization_id":"uuid","type":"ASSESSMENT","name":"Backend Test","slug":"backend-test","status":"ACTIVE"}` | `{"id":1,"organization_id":"...","type":"ASSESSMENT",...}` | 400 |
| Activities | PATCH | `/api/v1/organizations/{org_id}/activities/{activity_id}` | `Content-Type: application/json` | `{"name":"...","slug":"...","status":"ACTIVE"}` | `{...}` | 404 |
| Activities | DELETE | `/api/v1/organizations/{org_id}/activities/{activity_id}` | — | — | `{"deleted":true,"id":1}` | 404 |
| Organization Flow | GET | `/api/v1/organizations/{org_id}/members?limit=50&offset=0` | — | — | `{"items":[{...}],"total":0}` | — |
| Organization Flow | POST | `/api/v1/organizations/{org_id}/members` | `Content-Type: application/json` | `{"organization_id":"uuid","user_id":"uuid","role":"RECRUITER"}` | `{"id":1,"organization_id":"...","user_id":"...","role":"RECRUITER"}` | 400 |
| Organization Flow | GET | `/api/v1/organizations/{org_id}/invitations?status=PENDING` | — | — | `{"items":[{...}]}` | — |
| Organization Flow | POST | `/api/v1/organizations/{org_id}/invitations` | `Content-Type: application/json` | `{"email":"recruiter@example.com","role":"RECRUITER"}` | `{"id":1,"organization_id":"...","email":"...","token":"...","expires_at":"..."}` | — |
| Organization Flow | GET | `/api/v1/organizations/{org_id}/assessments?limit=20&offset=0` | — | — | `{"items":[{...}],"total":0}` | — |
| Organization Flow | POST | `/api/v1/organizations/{org_id}/assessments` | `Content-Type: application/json` | `{"organization_id":"uuid","name":"Backend Test","slug":"backend-test","description":"...","duration_minutes":60,"status":"DRAFT"}` | `{"id":1,"organization_id":"...","name":"...","slug":"...","status":"DRAFT"}` | 400 |

---

## 4. Organization Service — GraphQL

**Endpoint:** `POST /api/v1/organizations/graphql`  
**Headers:** `Content-Type: application/json`

| Tag | Operation | Request Body | Response |
|-----|-----------|---------------|----------|
| Query | health | `{"query":"{ health { status service } }"}` | `{"data":{"health":{"status":"ok","service":"organization-service"}}}` |
| Query | organizations | `{"query":"{ organizations(limit: 10, offset: 0) { items { id name slug } total } }"}` | `{"data":{"organizations":{"items":[...],"total":0}}}` |
| Query | organization | `{"query":"{ organization(slug: \"acme\") { id name slug } }"}` | `{"data":{"organization":{"id":"...","name":"...","slug":"acme"}}}` |
| Query | activities | `{"query":"{ activities(organizationId: \"uuid\") { items { id name type } total } }"}` | `{"data":{"activities":{"items":[...],"total":0}}}` |
| Query | organizationMembers | `{"query":"{ organizationMembers(organizationId: \"uuid\") { id userId role } }"}` | `{"data":{"organizationMembers":[...]}}` |
| Query | assessments | `{"query":"{ assessments(organizationId: \"uuid\") { id name slug status } }"}` | `{"data":{"assessments":[...]}}` |
| Mutation | createOrganization | `{"query":"mutation { createOrganization(input: {name: \"Acme\", slug: \"acme\"}) { id name slug } }"}` | `{"data":{"createOrganization":{"id":"...","name":"Acme","slug":"acme"}}}` |
| Mutation | updateOrganization | `{"query":"mutation { updateOrganization(id: \"uuid\", input: {name: \"New Name\"}) { id name slug } }"}` | `{"data":{"updateOrganization":{"id":"...","name":"New Name","slug":"..."}}}` |
| Mutation | createActivity | `{"query":"mutation { createActivity(input: {organizationId: \"uuid\", type: ASSESSMENT, name: \"Test\", slug: \"test\", status: ACTIVE}) { id name } }"}` | `{"data":{"createActivity":{"id":1,"name":"Test"}}}` |
| Mutation | createAssessment | `{"query":"mutation { createAssessment(input: {organizationId: \"uuid\", name: \"Backend Test\", slug: \"backend-test\", durationMinutes: 60}) { id name slug } }"}` | `{"data":{"createAssessment":{"id":1,"name":"Backend Test","slug":"backend-test"}}}` |
| Mutation | inviteMember | `{"query":"mutation { inviteMember(input: {organizationId: \"uuid\", email: \"u@ex.com\", role: RECRUITER}) { id email token } }"}` | `{"data":{"inviteMember":{"id":1,"email":"u@ex.com","token":"..."}}}` |
| Mutation | inviteCandidate | `{"query":"mutation { inviteCandidate(input: {assessmentId: 1, email: \"cand@ex.com\"}) { id email } }"}` | `{"data":{"inviteCandidate":{"id":1,"email":"cand@ex.com"}}}` |
| Mutation | addQuestion | `{"query":"mutation { addQuestion(input: {assessmentId: 1, type: MCQ, title: \"Q1\", content: \"...\", sortOrder: 0}) { id title } }"}` | `{"data":{"addQuestion":{"id":1,"title":"Q1"}}}` |
| Mutation | startAttempt | `{"query":"mutation { startAttempt(input: {assessmentId: 1, candidateEmail: \"c@ex.com\"}) { id status } }"}` | `{"data":{"startAttempt":{"id":1,"status":"IN_PROGRESS"}}}` |

---

## 5. Common Headers Reference

| Header | When | Example |
|--------|------|---------|
| Content-Type | POST/PATCH/PUT | `application/json` |
| Authorization | Protected routes | `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` |
| X-API-Key | (optional, if enabled) | `your-api-key` |
| X-Trace-ID | (optional, for debugging) | `uuid` |

---

## 6. cURL Examples

### Auth — Register
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","name":"Test User","password":"SecurePass123","role":"student"}'
```

### Auth — Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123"}'
```

### Auth — Me (with token)
```bash
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Organization — GraphQL Health
```bash
curl -X POST http://localhost:8000/api/v1/organizations/graphql \
  -H "Content-Type: application/json" \
  -d '{"query":"{ health { status service } }"}'
```

### Organization — Create Org
```bash
curl -X POST http://localhost:8000/api/v1/organizations \
  -H "Content-Type: application/json" \
  -d '{"name":"Acme Corp","slug":"acme-corp"}'
```
