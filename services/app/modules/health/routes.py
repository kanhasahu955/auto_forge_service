"""Health routes — single responsibility, one route per action."""
from fastapi import APIRouter

from app.modules.health.service import HealthService

router = APIRouter(prefix="/health", tags=["health"])
_service = HealthService()


@router.get("")
async def health() -> dict:
    """Health check endpoint."""
    return _service.get_status()
