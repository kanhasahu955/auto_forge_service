"""Health response schemas."""
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    service: str
    version: str = "0.1.0"
