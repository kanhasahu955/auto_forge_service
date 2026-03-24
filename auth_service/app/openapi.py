"""Complete OpenAPI/Swagger configuration — tags, security, examples, servers."""

from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi


def custom_openapi(app: FastAPI) -> dict[str, Any]:
    """Generate customized OpenAPI schema for Swagger/ReDoc."""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description or "",
        routes=app.routes,
    )

    # ─── Tags (order + descriptions) ─────────────────────────────────────
    openapi_schema["tags"] = [
        {
            "name": "Health",
            "description": "Liveness and readiness probes for Kubernetes, load balancers.",
        },
        {
            "name": "Auth",
            "description": "Sign up, log in, token refresh, logout. Public and protected endpoints.",
        },
        {
            "name": "Admin",
            "description": "Admin-only endpoints. Requires **org_admin** or **super_admin** role.",
        },
        {
            "name": "Realtime",
            "description": "WebSocket for push notifications and realtime updates.",
        },
    ]

    # ─── Servers ──────────────────────────────────────────────────────────
    # Paths already include the full path (e.g. /api/v1/auth/status). Do NOT add prefix here.
    openapi_schema["servers"] = [
        {"url": "/", "description": "Relative (API Gateway)"},
        {"url": "http://localhost:8001", "description": "Local development"},
        {"url": "https://api.example.com", "description": "Production (example)"},
    ]

    # ─── Security schemes ─────────────────────────────────────────────────
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT access token from login. Use: `Authorization: Bearer <token>`",
        },
        "CookieAuth": {
            "type": "apiKey",
            "in": "cookie",
            "name": "access_token",
            "description": "Access token in cookie (set via ?set_cookie=true on login)",
        },
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key",
            "description": "Optional API key for service-to-service calls.",
        },
    }

    # Per-route security is set on protected endpoints (no global security)

    # ─── Info extensions ─────────────────────────────────────────────────
    openapi_schema["info"]["contact"] = {
        "name": "API Support",
        "email": "support@example.com",
        "url": "https://example.com/support",
    }
    openapi_schema["info"]["license"] = {
        "name": "Proprietary",
        "url": "https://example.com/license",
    }
    openapi_schema["info"]["termsOfService"] = "https://example.com/terms"
    openapi_schema["info"]["x-logo"] = {"url": ""}

    # ─── Schema examples for ErrorResponse ────────────────────────────────
    if "components" not in openapi_schema:
        openapi_schema["components"] = {}
    if "schemas" not in openapi_schema["components"]:
        openapi_schema["components"]["schemas"] = {}

    openapi_schema["components"]["schemas"]["ErrorResponse"] = {
        "type": "object",
        "properties": {
            "success": {"type": "boolean", "example": False},
            "message": {"type": "string", "example": "Invalid email or password"},
            "code": {"type": "string", "example": "UNAUTHORIZED"},
            "details": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "field": {"type": "string"},
                        "message": {"type": "string"},
                        "code": {"type": "string"},
                    },
                },
            },
            "trace_id": {"type": "string", "example": "abc-123-def"},
        },
    }
    openapi_schema["components"]["schemas"]["ValidationError"] = {
        "type": "object",
        "properties": {
            "success": {"type": "boolean", "example": False},
            "message": {"type": "string", "example": "Validation error"},
            "code": {"type": "string", "example": "VALIDATION_ERROR"},
            "details": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "field": {"type": "string", "example": "body.email"},
                        "message": {"type": "string", "example": "Invalid email format"},
                    },
                },
            },
        },
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema
