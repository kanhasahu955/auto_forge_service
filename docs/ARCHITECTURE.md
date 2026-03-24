# AutoForge Platform — Microservices Architecture

## Core Services

| Service | Port | Feature Mapping | Responsibility |
|---------|------|-----------------|----------------|
| **auth** | 8001 | — | User auth, JWT, RBAC |
| **organization** | 8007 | — | Tenants, orgs, teams, batches |
| **question** | 8002 | Company question sets → tags | Question bank, versions, types, tags |
| **practice** | 8008 | DSA practice | Tracks, streaks, topic mastery |
| **assessment** | 8003 | Coding assessments | Timed tests, sections, invites |
| **attempt** | 8004 | — | Submissions, autosave, resumable |
| **execution** (judge) | 8005 | — | Code run, judge orchestration |
| **contest** | 8009 | Contests | Rankings, leaderboard (Redis + MySQL) |
| **interview** | 8010 | Interview IDE, AI interview | Live coding, pair programming |
| **reporting** | 8006 | Skill analytics | Reports, dashboards |
| **proctoring** | 8011 | Proctoring | Risk events, AI analysis |
| **billing** | 8012 | — | Plans, subscriptions |

## Feature → Module Mapping

| Feature | Module |``
|---------|--------|
| DSA practice | practice service |
| Contests | contest service |
| Coding assessments | assessment service |
| Interview IDE | interview service |
| Work sample projects | project-question type (question bank) |
| Plagiarism detection | risk engine (plagiarism worker) |
| Proctoring | proctoring service |
| Skill analytics | reporting service |
| Company question sets | question tags |
| Coding playback | MongoDB timeline (attempt/events) |
| Leaderboard | Redis + MySQL (contest service) |
| AI interview | interview service (+ AI module) |

## Question Types

| Type | Sub-types |
|------|-----------|
| **coding** | DSA, algorithms, data structures |
| **sql** | joins, aggregation |
| **mcq** | language fundamentals |
| **debug** | fix broken code |
| **project** | build API, fix UI bug |
| **system_design** | architecture answer |

## Workers

- **code-runner** — Execute code in sandbox
- **plagiarism** — Risk engine, similarity
- **analytics** — Usage processing
- **email** — Notifications, invites

## Data

- **MySQL** (auto_FORGE): All services
- **Redis**: Queues, cache, leaderboard shards, session state
- **MongoDB** (optional): Coding playback timeline
