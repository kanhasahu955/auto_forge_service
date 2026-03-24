#!/bin/bash
# AutoForge — Run all services in dev
set -e
cd "$(dirname "$0")/.."

echo "AutoForge dev — choose one:"
echo "  1. make dev       — Docker (MySQL+Redis+all services, hot reload)"
echo "  2. make dev-local — Local (requires MySQL+Redis, uses honcho)"
echo ""
echo "Gateway: http://localhost:8000"
