/**
 * PM2 ecosystem — BakeryWala v2 Backend
 * Run: pm2 start ecosystem.config.cjs
 *
 * Prereq: cd backend && uv sync (to install deps)
 */
const path = require("path");

const root = path.resolve(__dirname);

module.exports = {
  apps: [
    {
      name: "bakerywala-api",
      cwd: path.join(root, "services/api"),
      script: "uvicorn",
      args: "app.main:app --host 127.0.0.1 --port 8001",
      interpreter: path.join(root, ".venv/bin/python"),
      autorestart: true,
      watch: false,
      max_memory_restart: "300M",
      env: {
        API_APP_NAME: "bakerywala-api",
        API_API_PREFIX: "/api/v1",
        API_DEBUG: "false",
      },
    },
  ],
};
