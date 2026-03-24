# Bake stage — install dependencies
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder
WORKDIR /app

# Install deps (copy pyproject first for layer cache)
COPY pyproject.toml ./
RUN uv sync --no-install-project --no-dev

# Copy app and install project
COPY app/ ./app/
RUN uv sync --no-dev

# Run stage — minimal runtime
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/.venv/bin:$PATH"
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/app ./app
EXPOSE 8001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
