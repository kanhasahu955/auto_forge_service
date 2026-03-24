"""OpenAPI/Swagger configuration — tags, servers, GraphQL endpoint."""

from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi


def custom_openapi(app: FastAPI) -> dict[str, Any]:
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description or "",
        routes=app.routes,
    )

    openapi_schema["tags"] = [
        {"name": "GraphQL", "description": "GraphQL API — run queries and mutations. Playground: GET /graphql"},
        {"name": "Health", "description": "Liveness and readiness probes."},
        {"name": "Organizations", "description": "Tenants, organizations, teams, batches."},
    ]

    # Add GraphQL endpoint to Swagger so it can be run from the browser
    graphql_path = "/api/v1/organizations/graphql"
    if "paths" not in openapi_schema:
        openapi_schema["paths"] = {}
    openapi_schema["paths"][graphql_path] = {
        "get": {
            "tags": ["GraphQL"],
            "summary": "GraphQL Playground",
            "description": "Open in browser for interactive GraphiQL. Use POST below to execute queries from Swagger.",
            "responses": {"200": {"description": "GraphiQL UI"}},
        },
        "post": {
            "tags": ["GraphQL"],
            "summary": "Execute GraphQL",
            "description": "Send a GraphQL query or mutation. Example: `{ \"query\": \"{ health { status service } }\" }`",
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["query"],
                            "properties": {
                                "query": {
                                    "type": "string",
                                    "description": "GraphQL query or mutation",
                                    "example": "{ health { status service } }",
                                },
                                "variables": {"type": "object", "description": "Optional variables"},
                                "operationName": {"type": "string", "description": "Operation name if query has multiple"},
                            },
                        },
                        "example": {"query": "{ health { status service } }"},
                    }
                },
            },
            "responses": {
                "200": {
                    "description": "GraphQL response",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "data": {"type": "object"},
                                    "errors": {"type": "array", "items": {"type": "object"}},
                                },
                            },
                        }
                    },
                },
            },
        },
    }

    # Paths include full path; do NOT add prefix to servers
    openapi_schema["servers"] = [
        {"url": "/", "description": "Relative (API Gateway)"},
        {"url": "http://localhost:8007", "description": "Local development"},
        {"url": "https://api.example.com", "description": "Production (example)"},
    ]

    if "components" not in openapi_schema:
        openapi_schema["components"] = {}
    if "schemas" not in openapi_schema["components"]:
        openapi_schema["components"]["schemas"] = {}

    openapi_schema["components"]["schemas"]["ErrorResponse"] = {
        "type": "object",
        "properties": {
            "success": {"type": "boolean", "example": False},
            "message": {"type": "string"},
            "code": {"type": "string"},
            "details": {"type": "array", "items": {"type": "object"}},
            "trace_id": {"type": "string"},
        },
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema
