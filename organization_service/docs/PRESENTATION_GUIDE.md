# AutoForge — Client & Customer Presentation Guide

How to present AutoForge to clients and customers, and create animated GIFs.

---

## Presentation Files

| File | Use Case |
|------|----------|
| **autoforge-presentation.html** | Full slide deck (7 slides), auto-advances every 6s. Click or use arrow keys. |
| **autoforge-animated-demo.html** | Continuous animation — ideal for recording as GIF. |
| **assets/autoforge-demo.gif** | Pre-generated animated GIF. Run `uv run python scripts/generate_demo_gif.py` to create. |

---

## Opening the Presentation

```bash
# From organization_service
open docs/autoforge-presentation.html

# Or drag the file into Chrome/Firefox
```

### Presentation Controls
- **Click** anywhere → Next slide
- **→** or **Space** → Next slide
- **←** → Previous slide
- **Auto-advance** → Every 6 seconds

---

## Slide Content (for Presenter Notes)

### Slide 1: Title
- **AutoForge** — Smart Recruitment & Assessment Platform
- Tagline: "From hiring to evaluation — one platform for modern recruitment"

### Slide 2: The Challenge
- Manual screening → Unstructured tests → Delayed feedback → Lost candidates
- AutoForge changes that.

### Slide 3: The Solution
- **Company Signup** — Create org, invite team in seconds
- **Smart Assessments** — Coding, MCQ, SQL — timer-enabled, auto-evaluated
- **Instant Reports** — Scores, rankings, shortlist — at a glance

### Slide 4: How It Works
- 1. Create Assessment → 2. Add Questions → 3. Invite Candidates → 4. Get Reports

### Slide 5: Built for Everyone
- **Companies** — Manage teams, roles, assessments
- **Recruiters** — Create tests, invite candidates, shortlist
- **Candidates** — Take tests anytime, get instant feedback

### Slide 6: Key Features
- Timer-Enabled | Auto Evaluation | Email Invites

### Slide 7: CTA
- Ready to transform your hiring? Request Demo | Contact Us

---

## Creating an Animated GIF

### Option 1: Screen Record

1. Open **autoforge-animated-demo.html** in a browser (Chrome recommended).
2. Resize window to desired GIF size (e.g. 800×500).
3. Use a screen recorder:
   - **macOS:** `Cmd+Shift+5` (built-in) → Record selected portion
   - **OBS Studio:** Free, high quality
   - **Kap** (macOS): https://getkap.co — exports directly to GIF
   - **ScreenToGif** (Windows): https://www.screentogif.com
4. Record for 5–10 seconds (one full animation cycle).
5. Export as GIF.

### Option 2: Browser DevTools

1. Open **autoforge-presentation.html**
2. Open DevTools → Performance
3. Record while slides auto-advance
4. Use a GIF capture extension (e.g. "GIF Capture" for Chrome)

### Option 3: Online Tools

- **Ezgif:** https://ezgif.com/video-to-gif — Upload screen recording (mp4) → Convert to GIF
- **CloudConvert:** Upload video → GIF

---

## Recommended GIF Specs

| Setting | Value |
|---------|-------|
| Duration | 6–15 seconds |
| Frame rate | 10–15 fps |
| Resolution | 800×500 or 1024×576 |
| Loop | Infinite |

---

## Client-Facing Talking Points

1. **Problem:** "Manual hiring is slow and inconsistent."
2. **Solution:** "AutoForge automates assessments from invite to report."
3. **Flow:** "Company signs up → Recruiter creates test → Candidates take it → You get rankings."
4. **Benefits:** "Save time. Fair tests. Instant scores."
5. **CTA:** "Let's schedule a demo."

---

## Branding

- **Name:** AutoForge
- **Tagline:** Smart Recruitment & Assessment Platform
- **Colors:** Indigo (#6366f1), Green (#22c55e)
- **Font:** Plus Jakarta Sans
