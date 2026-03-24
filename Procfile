# AutoForge — Run all services (honcho start)
# env -u VIRTUAL_ENV avoids "does not match project environment" when backend/.venv is active
# make dev-local  (quiet) | make dev-local-verbose  (full logs)

auth: cd auth_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8001 --no-access-log --log-level info
organization: cd organization_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8007 --no-access-log --log-level info
question: cd question_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8002 --no-access-log --log-level info
practice: cd practice_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8008 --no-access-log --log-level info
assessment: cd assessment_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8003 --no-access-log --log-level info
attempt: cd attempt_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8004 --no-access-log --log-level info
judge: cd judge_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8005 --no-access-log --log-level info
contest: cd contest_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8009 --no-access-log --log-level info
interview: cd interview_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8010 --no-access-log --log-level info
reporting: cd reporting_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8006 --no-access-log --log-level info
proctoring: cd proctoring_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8011 --no-access-log --log-level info
billing: cd billing_service && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8012 --no-access-log --log-level info
gateway: cd gateway && env -u VIRTUAL_ENV uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 --no-access-log --log-level info
