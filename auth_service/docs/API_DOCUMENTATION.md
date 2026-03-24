# Auth Service — Complete API Documentation

Complete reference for REST API and GraphQL requests.

**Base URL:** `http://localhost:8001`  
**API Prefix:** `/api/v1/auth`  
**Full base:** `http://localhost:8001/api/v1/auth`

---

## Table of Contents

1. [Authentication](#authentication)
2. [Major User Roles](#major-user-roles)
3. [REST API](#rest-api)
4. [GraphQL API](#graphql-api)
5. [Error Responses](#error-responses)
6. [WebSocket](#websocket)

---

## Major User Roles

| Role | Enum Value | Capabilities |
|------|------------|--------------|
| **Super Admin** | `super_admin` | Manages platform; manages plans; approves organizations; monitors system; views audit logs |
| **Organization Admin** | `org_admin` | Manages institute/company account; creates recruiters/trainers; manages branding; creates assessments; views analytics |
| **Recruiter** | `recruiter` | Creates hiring assessments; invites candidates; reviews reports; shortlists candidates |
| **Interviewer** | `interviewer` | Conducts live interviews; reviews candidate reports; adds notes and ratings |
| **Trainer** | `trainer` | Creates practice tracks; assigns tests to students; views student progress |
| **Student / Candidate** | `student`, `candidate` | Practices coding; attends tests; gives AI interview; builds resume; tracks performance |

*Note: Reviewer role exists for future assessment/submission review workflows.*

### Role hierarchy (admin access)

- **super_admin** — Full platform access
- **org_admin** — Organization-level admin (RequireAdmin = org_admin OR super_admin)

---

## Authentication

### How to authenticate

| Method | Use Case | How |
|--------|----------|-----|
| **Bearer token** | API / mobile / SPA | `Authorization: Bearer <access_token>` |
| **Cookie** | Browser / SPA | `access_token` cookie (set via `?set_cookie=true` on login) |
| **API Key** | Service-to-service | `X-API-Key: <key>` (if `AUTH_API_KEY` is set) |

### Token flow

1. **Login** or **Register** → receive `access_token` and `refresh_token`
2. Use `access_token` in header or cookie for protected endpoints
3. When access token expires → call **Refresh** with `refresh_token` to get new tokens

---

## REST API

All REST endpoints use JSON request/response bodies unless noted.

### Health

#### GET `/health`

Health check. No auth required.

**Response:**

```json
{
  "status": "ok",
  "service": "auth-service"
}
```

**cURL:**

```bash
curl -X GET "http://localhost:8001/api/v1/auth/health"
```

---

#### GET `/status`

Connection status for database, Redis, WebSocket. No auth required.

**Response:**

```json
{
  "service": "auth-service",
  "database": {
    "status": "connected",
    "message": null
  },
  "redis": {
    "status": "connected",
    "message": null
  },
  "websocket": {
    "status": "enabled",
    "message": "ws://localhost:8001/api/v1/auth/ws"
  }
}
```

**cURL:**

```bash
curl -X GET "http://localhost:8001/api/v1/auth/status"
```

---

### Auth

#### POST `/register`

Create a new user account. No auth required.

**Request body:**

```json
{
  "email": "john@example.com",
  "password": "SecurePass123",
  "name": "John Doe",
  "role": "student"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| email | string | yes | Valid email |
| password | string | yes | Min 8 chars |
| name | string | yes | Full name (1–255 chars) |
| role | string | no | `super_admin`, `org_admin`, `recruiter`, `interviewer`, `trainer`, `student`, `candidate`, `reviewer` (default: `student`) |

**Response (200):** User object

```json
{
  "id": "uuid-here",
  "email": "john@example.com",
  "name": "John Doe",
  "tenant_id": null,
  "role": "student",
  "is_active": true,
  "email_verified": false,
  "created_at": "2024-01-15T10:00:00"
}
```

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"SecurePass123","name":"John Doe","role":"student"}'
```

---

#### POST `/login`

Authenticate with email and password. No auth required.

**Request body:**

```json
{
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**Query params:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| set_cookie | bool | false | If `true`, sets `access_token` in HttpOnly cookie |

**Response (200):**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600,
  "refresh_expires_in": 604800
}
```

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"SecurePass123"}'

# With cookie
curl -X POST "http://localhost:8001/api/v1/auth/login?set_cookie=true" \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"SecurePass123"}'
```

---

#### GET `/me`

Current authenticated user. Auth required (Bearer or cookie).

**Response (200):** User object (same as register)

**cURL:**

```bash
curl -X GET "http://localhost:8001/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

#### POST `/refresh`

Get new tokens using current Bearer token. Auth required.

**Query params:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| set_cookie | bool | false | If `true`, sets new `access_token` in cookie |

**Response (200):** Same as login

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/refresh" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

#### POST `/refresh-token`

Get new tokens using `refresh_token` from login. No Bearer required.

**Request body:**

```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response (200):** Same as login

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/refresh-token" \
  -H "Content-Type: application/json" \
  -d '{"refresh_token":"YOUR_REFRESH_TOKEN"}'
```

---

#### POST `/logout`

Clear access_token cookie. No auth required.

**Response (200):**

```json
{
  "message": "Logged out"
}
```

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/logout"
```

---

### Admin

#### GET `/admin/users`

List users (admin only). Auth required with `admin` or `super_admin` role.

**Response (200):**

```json
{
  "message": "Admin only",
  "user_id": "uuid"
}
```

**cURL:**

```bash
curl -X GET "http://localhost:8001/api/v1/auth/admin/users" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## GraphQL API

**Endpoint:** `POST http://localhost:8001/api/v1/auth/graphql`  
**Playground:** `GET http://localhost:8001/api/v1/auth/graphql` (open in browser)

### Authentication

- Add header: `Authorization: Bearer <access_token>` for protected operations
- Or rely on `access_token` cookie (set via REST login with `?set_cookie=true`)

### Schema overview

```graphql
type Query {
  health: HealthInfo!
  me: User!
}

type Mutation {
  register(input: RegisterInput!): User!
  login(input: LoginInput!): TokenPayload!
  refreshToken(input: RefreshTokenInput!): TokenPayload!
  refresh: TokenPayload!
}

type User {
  id: ID!
  email: String!
  name: String!
  tenantId: String
  role: String!
  isActive: Boolean!
  emailVerified: Boolean!
  createdAt: DateTime!
}

type TokenPayload {
  accessToken: String!
  refreshToken: String
  tokenType: String!
  expiresIn: Int!
  refreshExpiresIn: Int
}

type HealthInfo {
  status: String!
  service: String!
}

enum UserRole {
  SUPER_ADMIN
  ORG_ADMIN
  RECRUITER
  INTERVIEWER
  TRAINER
  STUDENT
  CANDIDATE
  REVIEWER
}

input RegisterInput {
  email: String!
  password: String!
  name: String!
  role: UserRole = STUDENT  # STUDENT | CANDIDATE | RECRUITER | INTERVIEWER | TRAINER | ORG_ADMIN | SUPER_ADMIN | REVIEWER
}

input LoginInput {
  email: String!
  password: String!
}

input RefreshTokenInput {
  refreshToken: String!
}
```

---

### Queries

#### health

Health check. No auth required.

```graphql
query Health {
  health {
    status
    service
  }
}
```

**Response:**

```json
{
  "data": {
    "health": {
      "status": "ok",
      "service": "auth-service"
    }
  }
}
```

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/graphql" \
  -H "Content-Type: application/json" \
  -d '{"query":"query { health { status service } }"}'
```

---

#### me

Current authenticated user. Auth required.

```graphql
query Me {
  me {
    id
    email
    name
    role
    isActive
    emailVerified
    createdAt
  }
}
```

**Response:**

```json
{
  "data": {
    "me": {
      "id": "uuid",
      "email": "john@example.com",
      "name": "John Doe",
      "role": "student",
      "isActive": true,
      "emailVerified": false,
      "createdAt": "2024-01-15T10:00:00"
    }
  }
}
```

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/graphql" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"query":"query { me { id email name role } }"}'
```

---

### Mutations

#### register

Sign up. No auth required.

```graphql
mutation Register {
  register(
    input: {
      email: "john@example.com"
      password: "SecurePass123"
      name: "John Doe"
      role: STUDENT
    }
  ) {
    id
    email
    name
    role
    isActive
    createdAt
  }
}
```

**cURL:**

```bash
curl -X POST "http://localhost:8001/api/v1/auth/graphql" \
  -H "Content-Type: application/json" \
  -d '{"query":"mutation { register(input: { email: \"john@example.com\", password: \"SecurePass123\", name: \"John Doe\", role: STUDENT }) { id email name role } }"}'
```

---

#### login

Log in. No auth required.

```graphql
mutation Login {
  login(input: { email: "john@example.com", password: "SecurePass123" }) {
    accessToken
    refreshToken
    tokenType
    expiresIn
    refreshExpiresIn
  }
}
```

**Response:**

```json
{
  "data": {
    "login": {
      "accessToken": "eyJ...",
      "refreshToken": "eyJ...",
      "tokenType": "bearer",
      "expiresIn": 3600,
      "refreshExpiresIn": 604800
    }
  }
}
```

---

#### refreshToken

Refresh using `refresh_token`. No auth required.

```graphql
mutation RefreshToken {
  refreshToken(input: { refreshToken: "YOUR_REFRESH_TOKEN_HERE" }) {
    accessToken
    refreshToken
    expiresIn
    refreshExpiresIn
  }
}
```

---

#### refresh

Refresh using current Bearer token. Auth required.

```graphql
mutation Refresh {
  refresh {
    accessToken
    refreshToken
    expiresIn
    refreshExpiresIn
  }
}
```

---

## Error Responses

### REST

Standard error format:

```json
{
  "success": false,
  "message": "Error message",
  "code": "ERROR_CODE",
  "details": [
    {
      "field": "body.email",
      "message": "Invalid email format"
    }
  ],
  "trace_id": "uuid-for-support"
}
```

### GraphQL

Errors appear in the `errors` array:

```json
{
  "data": null,
  "errors": [
    {
      "message": "Invalid token",
      "locations": [{"line": 2, "column": 3}],
      "path": ["me"]
    }
  ]
}
```

---

## WebSocket

**URL:** `ws://localhost:8001/api/v1/auth/ws`

Echo test: send text, receive `{"echo": "<your text>", "service": "auth"}`.

---

## Quick reference

| REST Endpoint | Method | Auth | Description |
|---------------|--------|------|-------------|
| `/health` | GET | No | Health check |
| `/status` | GET | No | Connection status |
| `/register` | POST | No | Sign up |
| `/login` | POST | No | Log in |
| `/me` | GET | Yes | Current user |
| `/refresh` | POST | Yes | Refresh (Bearer) |
| `/refresh-token` | POST | No | Refresh (body) |
| `/logout` | POST | No | Clear cookie |
| `/admin/users` | GET | Admin | List users |

| GraphQL | Type | Auth | Description |
|---------|------|------|-------------|
| `health` | Query | No | Health check |
| `me` | Query | Yes | Current user |
| `register` | Mutation | No | Sign up |
| `login` | Mutation | No | Log in |
| `refreshToken` | Mutation | No | Refresh (body) |
| `refresh` | Mutation | Yes | Refresh (Bearer) |
