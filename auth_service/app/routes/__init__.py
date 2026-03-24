"""All API routes — auth, admin, metrics, WebSocket. Single module with full Swagger docs."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, WebSocket, WebSocketDisconnect

from app.core.config import get_config
from app.core.logging_config import get_logger
from app.core.dependencies import SessionDep, get_current_user
from app.core.rbac import RequireAdmin
from app.controllers.auth_controller import login, me, refresh, refresh_by_token, register
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
)
from app.schemas.responses import (
    ConnectionStatus,
    HealthResponse,
    LogoutResponse,
    StatusResponse,
    TokenResponse,
    UserResponse,
)
from app.utils.cookie_helper import delete_access_token_cookie, set_access_token_cookie

cfg = get_config()
logger = get_logger("auth_service.routes")
router = APIRouter(prefix=cfg.api_prefix)


# ─── Health ─────────────────────────────────────────────────────────────────

@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns service status. Use for liveness/readiness probes.",
    tags=["Health"],
)
async def health() -> dict:
    return {"status": "ok", "service": cfg.app_name}


@router.get(
    "/status",
    response_model=StatusResponse,
    summary="Connection status",
    description="Real-time status of database, Redis, WebSocket. Use to verify all connections.",
    tags=["Health"],
)
async def status() -> dict:
    """Check database, Redis, WebSocket connection status."""
    from app.core.database import check_db_connected
    from app.core.redis_client import check_redis_connected

    db_ok, db_msg = await check_db_connected()
    redis_ok, redis_msg = await check_redis_connected()

    if not db_ok:
        logger.warning("connection_check", component="database", status="error", message=db_msg)
    if not redis_ok:
        logger.warning("connection_check", component="redis", status="error", message=redis_msg)

    ws_status = "enabled" if cfg.websocket_enabled else "disabled"
    ws_msg = f"ws://localhost:{cfg.port}{cfg.api_prefix}/ws" if cfg.websocket_enabled else None

    return {
        "service": cfg.app_name,
        "database": ConnectionStatus(
            status="connected" if db_ok else "error",
            message=None if db_ok else db_msg,
        ),
        "redis": ConnectionStatus(
            status="connected" if redis_ok else "error",
            message=None if redis_ok else redis_msg,
        ),
        "websocket": ConnectionStatus(
            status=ws_status,
            message=ws_msg,
        ),
    }


# ─── Auth ───────────────────────────────────────────────────────────────────

@router.post(
    "/register",
    response_model=UserResponse,
    summary="Sign up",
    description="Create a new user account. Roles: student, company, admin. Default is student.",
    tags=["Auth"],
    responses={
        200: {"description": "User created successfully"},
        409: {"description": "Email already registered"},
        422: {"description": "Validation error"},
    },
)
async def register_route(req: RegisterRequest, session: SessionDep):
    user = await register(req, session)
    # Return Pydantic model explicitly to avoid ORM/session issues during response serialization
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Log in",
    description="Authenticate with email and password. Returns access_token and refresh_token. Pass ?set_cookie=true to also set access_token in HttpOnly cookie.",
    tags=["Auth"],
    responses={
        200: {"description": "Login successful"},
        401: {"description": "Invalid email or password"},
        403: {"description": "User account deactivated"},
        422: {"description": "Validation error"},
        429: {"description": "Rate limit exceeded"},
    },
)
async def login_route(
    req: LoginRequest,
    response: Response,
    session: SessionDep,
    set_cookie: bool = Query(False, description="Set access_token in HttpOnly cookie"),
):
    token_response = await login(req, session)
    if set_cookie:
        set_access_token_cookie(response, token_response.access_token)
    return token_response


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Current user",
    description="Get authenticated user profile. Requires Bearer token or access_token cookie.",
    tags=["Auth"],
    responses={
        200: {"description": "User profile"},
        401: {"description": "Not authenticated or invalid token"},
        403: {"description": "User deactivated"},
    },
)
async def me_route(user: Annotated[User, Depends(get_current_user)]):
    return await me(user)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh (Bearer)",
    description="Get new access and refresh tokens using current Bearer token. Pass ?set_cookie=true to set cookie.",
    tags=["Auth"],
    responses={
        200: {"description": "New tokens issued"},
        401: {"description": "Invalid or expired token"},
    },
)
async def refresh_route(
    response: Response,
    user: Annotated[User, Depends(get_current_user)],
    set_cookie: bool = Query(False, description="Set access_token in HttpOnly cookie"),
):
    token_response = await refresh(user)
    if set_cookie:
        set_access_token_cookie(response, token_response.access_token)
    return token_response


@router.post(
    "/refresh-token",
    response_model=TokenResponse,
    summary="Refresh (body)",
    description="Get new tokens using refresh_token from login. No Bearer required. Use for mobile/SPA when access token expires.",
    tags=["Auth"],
    responses={
        200: {"description": "New tokens issued"},
        401: {"description": "Invalid or expired refresh token"},
        422: {"description": "Validation error"},
        429: {"description": "Rate limit exceeded"},
    },
)
async def refresh_token_route(
    req: RefreshTokenRequest,
    response: Response,
    session: SessionDep,
    set_cookie: bool = Query(False, description="Set access_token in HttpOnly cookie"),
):
    token_response = await refresh_by_token(req, session)
    if set_cookie:
        set_access_token_cookie(response, token_response.access_token)
    return token_response


@router.post(
    "/logout",
    response_model=LogoutResponse,
    summary="Log out",
    description="Clear access_token cookie. Always returns 200.",
    tags=["Auth"],
)
async def logout_route(response: Response):
    delete_access_token_cookie(response)
    return {"message": "Logged out"}


# ─── Admin (RBAC) ───────────────────────────────────────────────────────────

@router.get(
    "/admin/users",
    summary="List users (admin)",
    description="Admin only. List users. Requires org_admin or super_admin role.",
    tags=["Admin"],
    responses={
        200: {"description": "List of users (placeholder)"},
        401: {"description": "Not authenticated"},
        403: {"description": "Insufficient permissions"},
    },
)
async def list_users(user: RequireAdmin) -> dict:
    return {"message": "Admin only", "user_id": user.id}


# ─── Metrics (mounted at /metrics for Prometheus) ─────────────────────────────

metrics_router = APIRouter(tags=["Monitoring"])


@metrics_router.get(
    "/metrics",
    summary="Prometheus metrics",
    description="Prometheus scrape endpoint. Scrape by Prometheus for Grafana dashboards.",
    include_in_schema=False,
)
async def metrics(response: Response) -> str:
    try:
        from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

        body = generate_latest()
        response.headers["Content-Type"] = CONTENT_TYPE_LATEST
        return body
    except ImportError:
        response.status_code = 501
        return "# Prometheus client not installed"


# ─── WebSocket ──────────────────────────────────────────────────────────────

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    if not cfg.websocket_enabled:
        await websocket.close(code=4003)
        return
    await websocket.accept()
    client = websocket.client.host if websocket.client else "unknown"
    logger.info("websocket_client_connected", component="websocket", client=client)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({"echo": data, "service": cfg.service_name})
    except WebSocketDisconnect:
        logger.info("websocket_client_disconnected", component="websocket", client=client)


__all__ = ["router", "metrics_router"]
