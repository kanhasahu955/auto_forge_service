# AutoForge — Complete Flow, Technologies & Roadmap

> Detailed documentation: **flows**, **technologies used**, **how it works**, **what it helps**, and **roadmap**.

---

## Visual Diagrams

| Diagram | Purpose |
|---------|---------|
| [Complete Flow with Technologies](assets/autoforge-complete-flow-with-technologies.png) | Request path, services, tech stack |
| [Detailed Roadmap](assets/autoforge-detailed-roadmap.png) | Learning path + implementation phases |

---

## 1. Request Flow — How a Request Works

### 1.1 High-Level Request Path

```
User (Nuxt frontend)
    → Gateway (FastAPI, port 8000)
    → Route matched (e.g. /api/v1/auth/*)
    → Forward to Auth Service (httpx)
    → Auth Service (FastAPI, port 8001)
    → MySQL (users) / Redis (sessions)
    → Response back through Gateway → User
```

### 1.2 Technologies by Layer

| Layer | Technology | How It Works | What It Helps |
|-------|------------|--------------|---------------|
| **Client** | Nuxt 4, Vue 3, Axios | SPA/SSR, components, HTTP calls | Fast UI, SEO, type-safe API calls |
| **Gateway** | FastAPI, httpx | Receives request, matches route, proxies to service | Single entry point, load distribution |
| **Services** | FastAPI, Uvicorn | Async handlers, Pydantic validation | Scalable, typed APIs |
| **ORM** | SQLAlchemy (async) | Queries, migrations | Consistent data access |
| **Cache/Queue** | Redis | Sessions, arq jobs, leaderboard | Speed, background jobs |
| **Realtime** | WebSocket (Starlette) | Upgrade HTTP → WS, events | Live updates, autosave |

---

## 2. Complete Flows — Step by Step

### 2.1 Learning Flow (Beginner → Pro → Master)

| Step | Action | Technologies Used | How It Works | What It Helps |
|------|--------|-------------------|--------------|---------------|
| 1 | User selects tech stack (e.g. Python, React) | Nuxt, Pinia, REST | Frontend sends selection to API | Clear starting point |
| 2 | AI suggests roadmap (industry, salary, demand) | AI Roadmap Engine | LLM + market data → path | Choose high-value skills |
| 3 | Learning path generated | Practice + Question services | Topics, lessons, difficulty order | Guided progression |
| 4 | User opens lesson | Nuxt, Monaco (optional) | Fetch lesson content from Question service | Structured learning |
| 5 | Per lesson: Quiz | Assessment + Question | MCQ/quiz from question bank | Reinforce concepts |
| 6 | Per lesson: Notes | Question service, DB | Stored notes, markdown | Quick reference |
| 7 | Per lesson: Video (Udemy-style) | Video storage, player | Stream/playback with pause, seek | Visual learning |
| 8 | Coding practice with AI help | Judge + Monaco + AI Instructor | Code runs in Docker, AI gives hints | Learn by doing |
| 9 | AI Instructor for doubts | AI module, Interview service | Chat/completion API | 24/7 tutoring |
| 10 | Track streak, mastery | Practice service, Redis | Daily solve count, topic mastery | Motivation, gamification |

### 2.2 Assessment Flow (Recruiter → Candidate → Report)

| Step | Action | Technologies Used | How It Works | What It Helps |
|------|--------|-------------------|--------------|---------------|
| 1 | Recruiter creates assessment | Assessment service | REST: `POST /assessments` | Define test structure |
| 2 | Add questions (MCQ, coding, SQL) | Question + Assessment | Link questions, sections | Flexible test design |
| 3 | Invite candidates | Organization, Email worker | Invitations, email sent via arq | Scalable invites |
| 4 | Candidate starts attempt | Attempt service, WebSocket | Create attempt, start timer | Timed, resumable |
| 5 | Autosave code/answers | Attempt WS, Redis | Events streamed, saved periodically | No data loss |
| 6 | Proctoring events streamed | Proctoring service, WS | Tab switch, webcam → events | Integrity |
| 7 | Candidate submits | Attempt, Judge | Submit → enqueue job | Async execution |
| 8 | Code runs in sandbox | code-runner worker, Docker | arq picks job, runs in container | Safe, isolated run |
| 9 | Plagiarism check | Plagiarism worker, arq | Similarity + AI-use heuristics | Fair evaluation |
| 10 | Report generated | Reporting service | Scores, rankings, risk flags | Shortlist, decisions |

### 2.3 Interview Flow (Technical + HR)

| Step | Action | Technologies Used | How It Works | What It Helps |
|------|--------|-------------------|--------------|---------------|
| 1 | Create/schedule room | Interview service | `POST /rooms` | Booking |
| 2 | Candidate joins | Interview WS, Monaco | WebSocket, shared editor | Live session |
| 3 | Mock Technical (AI) | AI Interviewer, Judge | AI asks coding Q, user codes, AI evaluates | Practice rounds |
| 4 | Mock HR (AI) | AI Interviewer | Voice/text Q&A, feedback | Soft skills |
| 5 | Real Interview Web | Interview, Proctoring | Human or AI, proctored | Real-world sim |
| 6 | Communication prepare | AI Communication Coach | Talking AI, tips | Articulation, confidence |

### 2.4 Practice Flow (DSA, Company Questions)

| Step | Action | Technologies Used | How It Works | What It Helps |
|------|--------|-------------------|--------------|---------------|
| 1 | Select track (e.g. Arrays) | Practice service | `GET /tracks` | Topic focus |
| 2 | Pick question | Question service | Filter by tags, difficulty | Targeted practice |
| 3 | Code in Monaco | Nuxt, Monaco | Editor in browser | Familiar IDE |
| 4 | Run code | Judge, code-runner | Execute in Docker | Immediate feedback |
| 5 | Submit, get result | Attempt, Judge | Store submission, score | Track progress |
| 6 | Streak updated | Practice, Redis | Daily count | Engagement |

---

## 3. Technology → Feature Mapping

### 3.1 By Service

| Service | Port | Tech Stack | Responsibilities |
|---------|------|------------|------------------|
| **Gateway** | 8000 | FastAPI, httpx | Route, proxy, health |
| **Auth** | 8001 | FastAPI, JWT, bcrypt, Redis | Login, tokens, sessions |
| **Question** | 8002 | FastAPI, SQLAlchemy | Bank, types, tags, versions |
| **Assessment** | 8003 | FastAPI | Tests, sections, invites |
| **Attempt** | 8004 | FastAPI, WebSocket, Redis | Submissions, autosave |
| **Judge** | 8005 | FastAPI, arq, Docker | Orchestrate execution |
| **Reporting** | 8006 | FastAPI | Reports, analytics |
| **Organization** | 8007 | FastAPI, GraphQL | Orgs, teams, batches |
| **Practice** | 8008 | FastAPI | Tracks, streaks, mastery |
| **Contest** | 8009 | FastAPI, Redis | Leaderboard, rankings |
| **Interview** | 8010 | FastAPI, WebSocket, Monaco | Rooms, AI interview |
| **Proctoring** | 8011 | FastAPI, WebSocket | Events, risk scoring |
| **Billing** | 8012 | FastAPI | Plans, subscriptions |

### 3.2 By Worker

| Worker | Tech | How It Works | What It Helps |
|--------|------|--------------|---------------|
| **code-runner** | arq, Redis, Docker | Picks job from queue, runs code in container | Safe execution |
| **plagiarism** | arq, Redis | AST/similarity, AI-use heuristics | Fairness |
| **analytics** | arq | Process events, aggregate | Insights |
| **email** | arq, fastapi-mail | Send invites, notifications | Communication |

---

## 4. Detailed Roadmap

### 4.1 Learning Path Roadmap (Feature — Stack-Based)

User-selected stack → AI-suggested progression:

| Phase | Level | Content | Technologies Involved |
|-------|-------|---------|------------------------|
| **Phase 1** | Beginner | Basics, syntax, first programs | Question, Practice, AI |
| **Phase 2** | Pro | DSA, projects, mock interviews | Judge, Interview, AI |
| **Phase 3** | Master | System design, real interviews | Interview, Proctoring, Reporting |

### 4.2 Implementation Roadmap (Platform Build)

| Phase | Focus | Deliverables |
|-------|-------|--------------|
| **Phase 1 — Core** | Auth, Question, Assessment, Attempt, Judge | Register, login, create test, attempt, run code |
| **Phase 2 — Practice** | Practice, Contest, Streaks | Tracks, company Qs, leaderboard |
| **Phase 3 — Interview** | Interview service, shared editor | Rooms, live coding |
| **Phase 4 — Proctoring** | Events, risk scoring | Tab switch, webcam, reports |
| **Phase 5 — AI** | Roadmap, Instructor, Interviewer | AI suggestions, mock interviews |
| **Phase 6 — Learning** | Lessons, Quizzes, Notes, Videos | Full learning path, Udemy-style |
| **Phase 7 — Communication** | Talking AI, HR mock | Voice, soft skills prep |

### 4.3 API → Service Routing

| API Path | Service | Purpose |
|----------|---------|---------|
| `/api/v1/auth/*` | auth | Auth flows |
| `/api/v1/organizations/*` | organization | Orgs, teams |
| `/api/v1/questions/*` | question | Question bank |
| `/api/v1/practice/*` | practice | Tracks, streaks |
| `/api/v1/assessments/*` | assessment | Tests |
| `/api/v1/attempts/*` | attempt | Submissions |
| `/api/v1/judge/*` | execution | Code run |
| `/api/v1/contests/*` | contest | Contests |
| `/api/v1/interviews/*` | interview | Interview rooms |
| `/api/v1/reports/*` | reporting | Reports |
| `/api/v1/proctoring/*` | proctoring | Proctoring |
| `/api/v1/billing/*` | billing | Billing |

---

## 5. Data Flow Summary

```
                    ┌─────────────────────────────────────────────┐
                    │              Nuxt Frontend                   │
                    │  (Vue, Pinia, Monaco, Axios, WebSocket)      │
                    └─────────────────────┬───────────────────────┘
                                          │
                                          ▼
                    ┌─────────────────────────────────────────────┐
                    │           Gateway (FastAPI, 8000)            │
                    │  Routes: /auth, /questions, /attempts, etc.  │
                    └─────────────────────┬───────────────────────┘
                                          │
         ┌────────────────────────────────┼────────────────────────────────┐
         │                │               │                │                │
         ▼                ▼               ▼                ▼                ▼
    ┌─────────┐     ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
    │  Auth   │     │ Question │    │ Attempt  │    │  Judge   │    │Interview │
    │  8001   │     │  8002    │    │  8004    │    │  8005    │    │  8010    │
    └────┬────┘     └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘
         │               │               │               │               │
         └───────────────┴───────────────┴───────┬───────┴───────────────┘
                                                 │
                         ┌──────────────────────┼──────────────────────┐
                         │                      │                      │
                         ▼                      ▼                      ▼
                    ┌─────────┐            ┌─────────┐            ┌─────────┐
                    │  MySQL │            │  Redis  │            │ Workers │
                    │(auto_FORGE)         │(cache,  │            │(arq,    │
                    │                    │ queue)  │            │ Docker) │
                    └─────────┘            └─────────┘            └─────────┘
```

---

## 6. What It Helps — By User Type

| User | Key Flows | What They Get |
|------|-----------|---------------|
| **Learner** | Learning path, practice, mock interview | Roadmap, lessons, quizzes, videos, AI tutor, interview prep |
| **Candidate** | Assessment, interview | Fair tests, proctored, instant feedback |
| **Recruiter** | Assessment, invites, reports | Create tests, invite at scale, shortlist |
| **Institute** | Batches, proctored exams | Batch management, analytics |
| **Platform** | Billing, multi-tenant | Monetization, extensibility |

---

## 7. Related Documents

- [ARCHITECTURE.md](ARCHITECTURE.md) — Service layout
- [PLATFORM_GUIDE.md](PLATFORM_GUIDE.md) — Endpoints, how to run
- [COMPLETE_STACK.md](COMPLETE_STACK.md) — Libraries, what helps what
- [AUTOFORGE_FEATURES_AND_FLOW.md](AUTOFORGE_FEATURES_AND_FLOW.md) — Feature map, AI modules

---

## 8. Image Paths

- `assets/autoforge-complete-flow-with-technologies.png` — Flow + tech stack
- `assets/autoforge-detailed-roadmap.png` — Learning & implementation roadmap
