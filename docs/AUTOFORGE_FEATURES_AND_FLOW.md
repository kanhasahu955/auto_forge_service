# AutoForge — Complete Features, Flow & Architecture

> From **beginner to professional master** — AI-powered learning, practice, and real interview preparation.

---

## Visual Diagrams

| Diagram | Purpose |
|--------|---------|
| [Full Feature Architecture](assets/autoforge-full-feature-architecture.png) | All AI features, learning system, assessments, workers |
| [Learning Journey Flow](assets/autoforge-learning-journey-flow.png) | Stack → Roadmap → Lessons → Quizzes → Videos → Interview |
| [AI Services Architecture](assets/autoforge-ai-services-architecture.png) | AI instructor, interviewer, roadmap, communication coach |
| [Complete Process Flow](assets/autoforge-complete-process-flow.png) | End-to-end user journey |
| [Technologies Overview](assets/autoforge-technologies-overview.png) | Frontend, backend, AI stack |

---

## 1. Feature Map — What AutoForge Provides

### 1.1 Learning Path (AI-Powered)

| Feature | Description | What It Helps |
|---------|-------------|---------------|
| **Roadmap** | AI-generated roadmap for selected tech stack | Clear progression, industry-aligned |
| **Skillset** | Skills mapped to lessons, topics, levels | Know what to learn next |
| **Lessons** | Structured content per topic | Learn step-by-step |
| **Quizzes** | Quiz per lesson | Reinforce learning |
| **Notes** | Notes per lesson | Quick reference, revision |
| **Videos** | Video per lesson, Udemy-style playback | Visual learning, pause/seek |
| **AI Suggest** | AI recommends path based on industry, salary, demand | Choose high-value skills |
| **Year-wise demand** | Demand trends by year | Plan career ahead |

### 1.2 Practice & Coding

| Feature | Description | What It Helps |
|---------|-------------|---------------|
| **Coding practice** | DSA, algorithms, company questions | Hands-on coding |
| **AI help** | Hints, explanations, debugging tips | Learn while stuck |
| **Code execution** | Sandbox, realtime run | Immediate feedback |
| **Realtime editor** | Monaco, shared editor for interviews | Live coding sessions |

### 1.3 Assessments & Proctoring

| Feature | Description | What It Helps |
|---------|-------------|---------------|
| **Assessments** | Timed tests, MCQ, coding, SQL | Simulate real exams |
| **Proctoring** | Tab switch, webcam, risk events | Integrity, anti-cheat |
| **Workers** | code-runner, plagiarism, analytics, email | Background jobs |
| **Plagiarism** | Code similarity, AI-use detection | Fair evaluation |

### 1.4 AI Instructor & Teaching

| Feature | Description | What It Helps |
|---------|-------------|---------------|
| **AI Instructor** | Explain concepts, answer questions | 24/7 tutor |
| **AI Teach** | Tailored explanations per level | Beginner-friendly |
| **AI Suggest** | Better path based on goals | Optimize learning |
| **Learning path** | Stack → roadmap → lessons | Guided journey |

### 1.5 Interview Preparation

| Feature | Description | What It Helps |
|---------|-------------|---------------|
| **AI Mock Interview (Technical)** | AI asks coding questions, evaluates | Practice technical rounds |
| **AI Mock Interview (HR)** | AI simulates HR rounds | Practice soft skills |
| **Real Interview Web** | Live interview via web (Technical + HR) | Real-world simulation |
| **Coding interview with AI** | AI as interviewer in coding session | Realtime coding interview |
| **Communication prepare** | AI helps with speaking, articulation | Communication growth |
| **Talking AI** | Voice-based AI interaction | Realistic conversation |

### 1.6 Level Progression

| Level | Description |
|-------|-------------|
| **Beginner** | Basics, fundamentals, intro lessons |
| **Pro** | Intermediate topics, projects, mock interviews |
| **Professional Master** | Advanced, system design, real interviews |

---

## 2. Complete User Flow

### 2.1 Learning Flow

```
Select Tech Stack
    → AI suggests Roadmap (industry, salary, demand)
    → Learning Path generated
    → Lessons per topic
    → Per lesson: Quiz + Notes + Video (Udemy-style)
    → Coding practice with AI help
    → AI Instructor for doubts
```

### 2.2 Interview Flow

```
Communication prepare (AI)
    → Mock Technical Interview (AI)
    → Mock HR Interview (AI)
    → Real Interview Web (Technical + HR)
    → Proctoring + Workers (anti-cheat)
```

### 2.3 Assessment Flow

```
Recruiter creates assessment
    → Candidate takes test
    → Proctoring events streamed
    → Code runs (worker)
    → Plagiarism check (worker)
    → Report generated
```

---

## 3. AI Services Architecture

| AI Module | Input | Output |
|-----------|-------|--------|
| **Roadmap Engine** | Stack, goal, industry | Roadmap, path, demand data |
| **AI Instructor** | Question, context, level | Explanation, hints |
| **AI Interviewer** | Interview type (tech/HR) | Questions, evaluation |
| **Communication Coach** | User speech/text | Feedback, tips |
| **Learning Path** | Stack, current level | Next steps, lessons |

---

## 4. Technology Stack (Reference)

| Layer | Technologies |
|-------|--------------|
| **Frontend** | Nuxt 4, Vue 3, Pinia, Monaco, Tailwind, WebSocket |
| **Backend** | FastAPI, Gateway, 12 microservices |
| **Workers** | code-runner, plagiarism, analytics, email |
| **Data** | MySQL, Redis, MongoDB (playback) |
| **Realtime** | WebSocket, Socket.io (optional) |
| **AI** | Instructor, Interviewer, Roadmap, Communication |

---

## 5. Image Paths (project assets)

Within `backend/docs/`:

- `assets/autoforge-full-feature-architecture.png`
- `assets/autoforge-learning-journey-flow.png`
- `assets/autoforge-ai-services-architecture.png`
- `assets/autoforge-complete-process-flow.png`
- `assets/autoforge-technologies-overview.png`
