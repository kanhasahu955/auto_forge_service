"""Domain modules: isolated, reusable, single-responsibility."""
from app.modules.health import router as health_router
from app.modules.users import router as users_router

ROUTERS = [
    ("health", health_router),
    ("users", users_router),
]
