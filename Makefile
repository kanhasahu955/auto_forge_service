# AutoForge Platform — Microservices Makefile
.PHONY: help install dev dev-local dev-local-verbose auth organization question practice assessment attempt judge contest interview reporting proctoring billing gateway docker-up docker-down clean api-docs api-docs-excel

help:
	@echo "AutoForge Platform — Core Services"
	@echo ""
	@echo "  make dev              Run ALL services in Docker (hot reload)"
	@echo "  make dev-local        Run locally (auto-install + start all)"
	@echo "  make dev-local-verbose  Run locally with full request/access logs"
	@echo ""
	@echo "  auth            :8001  | organization  :8007  | question :8002"
	@echo "  practice        :8008  | assessment    :8003  | attempt  :8004"
	@echo "  judge           :8005  | contest       :8009  | interview:8010"
	@echo "  reporting       :8006  | proctoring    :8011  | billing  :8012"
	@echo "  gateway         :8000"
	@echo "  docker-up       Start all via Docker (detached)"
	@echo "  api-docs        Generate per-service API CSVs (Auth, Organization)"
	@echo "  api-docs-excel  Generate API_REFERENCE.xlsx with one sheet per service (needs: pip install openpyxl)"

dev:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up

dev-local: install
	@command -v honcho >/dev/null 2>&1 || (echo "Installing honcho..." && python3 -m pip install honcho -q)
	@echo "Starting all services..."
	honcho start -f Procfile

dev-local-verbose: install
	@command -v honcho >/dev/null 2>&1 || (echo "Installing honcho..." && python3 -m pip install honcho -q)
	@echo "Starting all services (verbose)..."
	honcho start -f Procfile.verbose

# Install deps for all services (uv sync). Run automatically before dev-local.
install:
	@echo "Installing dependencies..."
	@uv sync 2>/dev/null || true
	@for d in auth_service organization_service question_service practice_service \
		assessment_service attempt_service judge_service contest_service \
		interview_service reporting_service proctoring_service billing_service gateway; do \
		(cd $$d && uv sync 2>/dev/null) || true; \
	done
	@echo "Dependencies ready."

auth:
	@echo "Starting auth service on :8001..."
	@cd auth_service && PYTHONUNBUFFERED=1 PYTHONPATH=. AUTH_RELOAD=true uv run python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001 --loop asyncio
auh: auth
auth-raw:
	cd auth_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8001

question:
	cd question_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8002

assessment:
	cd assessment_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8003

attempt:
	cd attempt_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8004

judge:
	cd judge_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8005

reporting:
	cd reporting_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8006

organization:
	@echo "Starting organization service on :8007..."
	@cd organization_service && PYTHONUNBUFFERED=1 PYTHONPATH=. ORG_RELOAD=true uv run python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8007 --loop asyncio

practice:
	cd practice_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8008

contest:
	cd contest_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8009

interview:
	cd interview_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8010

proctoring:
	cd proctoring_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8011

billing:
	cd billing_service && uvicorn app.main:app --reload --host 127.0.0.1 --port 8012

gateway:
	cd gateway && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true

# API docs: per-service CSVs (always available)
api-docs:
	@echo "Per-service API reference CSVs (with tags):"
	@echo "  docs/API_REFERENCE_Auth.csv"
	@echo "  docs/API_REFERENCE_Organization.csv"
	@echo "Import each as a sheet in Excel: Data > From Text/CSV > select file > Load"

# API docs: single Excel with Auth + Organization sheets (requires openpyxl)
# Run: cd backend && make api-docs-excel
# Or without make: ./docs/scripts/generate_api_excel.sh
ROOT := $(dir $(abspath $(firstword $(MAKEFILE_LIST))))
api-docs-excel:
	@cd "$(ROOT)" && (pip install openpyxl -q 2>/dev/null || pip3 install openpyxl -q 2>/dev/null || python3 -m pip install openpyxl -q 2>/dev/null || true) && (python docs/scripts/generate_api_reference_excel.py || python3 docs/scripts/generate_api_reference_excel.py)
