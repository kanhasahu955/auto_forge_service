// PM2 config for backend services (bare-metal, no Docker)
// Prereq: cd into each service and run `uv sync`
// Run: pm2 start ecosystem.config.js
// Use nginx to reverse-proxy to these ports

module.exports = {
  apps: [
    { name: "auth", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8001", cwd: "./auth_service", interpreter: "none", exec_mode: "fork" },
    { name: "gateway", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8000", cwd: "./gateway", interpreter: "none", exec_mode: "fork" },
    { name: "question", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8002", cwd: "./question_service", interpreter: "none", exec_mode: "fork" },
    { name: "assessment", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8003", cwd: "./assessment_service", interpreter: "none", exec_mode: "fork" },
    { name: "attempt", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8004", cwd: "./attempt_service", interpreter: "none", exec_mode: "fork" },
    { name: "judge", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8005", cwd: "./judge_service", interpreter: "none", exec_mode: "fork" },
    { name: "reporting", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8006", cwd: "./reporting_service", interpreter: "none", exec_mode: "fork" },
    { name: "organization", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8007", cwd: "./organization_service", interpreter: "none", exec_mode: "fork" },
    { name: "practice", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8008", cwd: "./practice_service", interpreter: "none", exec_mode: "fork" },
    { name: "contest", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8009", cwd: "./contest_service", interpreter: "none", exec_mode: "fork" },
    { name: "interview", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8010", cwd: "./interview_service", interpreter: "none", exec_mode: "fork" },
    { name: "proctoring", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8011", cwd: "./proctoring_service", interpreter: "none", exec_mode: "fork" },
    { name: "billing", script: "uv", args: "run uvicorn app.main:app --host 127.0.0.1 --port 8012", cwd: "./billing_service", interpreter: "none", exec_mode: "fork" },
  ],
};
