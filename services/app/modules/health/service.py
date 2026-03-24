"""Health business logic — OOP service."""
from app.config import get_config


class HealthService:
    """Health check service."""

    def __init__(self) -> None:
        self._config = get_config()

    def get_status(self) -> dict:
        """Return health status."""
        return {
            "status": "ok",
            "service": self._config.app_name,
            "version": "0.1.0",
        }
