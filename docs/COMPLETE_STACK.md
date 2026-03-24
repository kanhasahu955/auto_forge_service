# AutoForge Complete Tech Stack

> **What helps what** – Libraries, frameworks, and services used across the application.

---

## Visual diagrams

| Diagram | Path |
|--------|------|
| Complete Tech Stack | [docs/assets/autoforge-complete-tech-stack.png](assets/autoforge-complete-tech-stack.png) |
| Python Libraries | [docs/assets/autoforge-python-libraries.png](assets/autoforge-python-libraries.png) |
| Frontend & Realtime | [docs/assets/autoforge-frontend-realtime.png](assets/autoforge-frontend-realtime.png) |
| AI & Anti-cheat | [docs/assets/autoforge-ai-anticheat.png](assets/autoforge-ai-anticheat.png) |

---

## 1. Python backend (FastAPI microservices)

| Library | Purpose | What it helps |
|---------|---------|---------------|
| **FastAPI** | API framework | REST + OpenAPI, type hints, validation |
| **Uvicorn** | ASGI server | Async HTTP, WebSocket support |
| **SQLAlchemy** (async) | ORM | Database models, migrations, queries |
| **aiomysql** | MySQL driver | Async MySQL for SQLAlchemy |
| **Pydantic** | Schemas & validation | Request/response models, env config |
| **Redis** | Cache & queues | Sessions, rate limiting, task queues |
| **Strawberry GraphQL** | GraphQL | GraphQL schema and resolvers |
| **python-jose** | JWT | Token creation/verification |
| **bcrypt** | Password hashing | Secure password storage |
| **slowapi** | Rate limiting | Throttling, abuse protection |
| **structlog** | Logging | Structured logs for debugging |
| **httpx** | HTTP client | Async calls between services |
| **fastapi-mail** | Email | Sending transactional emails |
| **email-validator** | Validation | Email format checks |
| **arq** | Task queue | Background jobs (Redis) |
| **Docker** (SDK) | Sandbox | Isolated code execution |

---

## 2. Frontend (Nuxt.js)

| Library | Purpose | What it helps |
|---------|---------|---------------|
| **Nuxt 4** | Meta-framework | SSR, routing, modules |
| **Vue 3** | UI framework | Components, reactivity |
| **Pinia** | State management | Centralized state, persistence |
| **Tailwind CSS** | Styling | Utility-first CSS |
| **Monaco Editor** | Code editor | Syntax highlighting, autocomplete |
| **Axios** | HTTP client | API calls, interceptors |
| **VueUse** | Composition utilities | Hooks, composables |
| **VueUse Motion** | Animations | Page/component animations |
| **lucide-vue-next** | Icons | Icon set |
| **vue-toastification** | Toasts | Notifications |
| **dayjs** | Dates | Date parsing, formatting |
| **zod** | Validation | Schema validation (forms, API) |

---

## 3. Realtime (WebSocket / Socket.io)

| Component | Purpose | What it helps |
|-----------|---------|---------------|
| **Starlette WebSocket** | WS server | FastAPI uses Starlette under the hood |
| **Uvicorn** | ASGI | WebSocket upgrade, keep-alive |
| **Socket.io** (optional) | Realtime abstraction | Fallback, rooms, namespaces (if added) |
| **Redis Pub/Sub** | Broadcast | Multi-instance event broadcasting |

**Services with WebSockets:** Auth, Attempt, Contest, Interview, Proctoring.

---

## 4. Fastify (API gateway / optional)

If Fastify is used as gateway or Node service:

| Library | Purpose | What it helps |
|---------|---------|---------------|
| **Fastify** | HTTP server | Fast Node.js server |
| **@fastify/websocket** | WebSocket | Bidirectional realtime |
| **@fastify/cors** | CORS | Cross-origin requests |
| **socket.io** | Realtime | Rooms, reconnection, fallback |

---

## 5. AI integration

| Area | Usage | What it helps |
|------|-------|---------------|
| **Proctoring** | Risk analysis | Behavioral flags, anomaly detection |
| **Interview** | Interview assistant | AI-guided questions, evaluation |
| **Plagiarism** | Heuristics | AI-use patterns, similarity scoring |

---

## 6. Anti-cheat & proctoring

| Component | Purpose | What it helps |
|-----------|---------|---------------|
| **Proctoring service** | Event ingestion | Webcam, tab switch, focus loss |
| **Risk events** | Scoring | Aggregated risk per attempt |
| **Plagiarism worker** | Code similarity | AST/structural comparison |
| **AI heuristics** | AI-use detection | Pattern analysis for AI-generated code |

---

## Image paths

Within `backend/docs/`:

- `assets/autoforge-complete-tech-stack.png`
- `assets/autoforge-python-libraries.png`
- `assets/autoforge-frontend-realtime.png`
- `assets/autoforge-ai-anticheat.png`
