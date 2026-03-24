"""Response schemas — token, user (reuses model_schemas), OpenAPI descriptions."""

from pydantic import BaseModel, Field

from app.common.schemas import ApiResponse
from app.schemas.model_schemas import UserResponseSchema


class TokenResponse(BaseModel):
    """JWT token response — access + refresh tokens."""

    access_token: str = Field(..., description="JWT access token for Authorization header")
    refresh_token: str | None = Field(None, description="Refresh token for obtaining new access token")
    token_type: str = Field(default="bearer", description="Token type, always 'bearer'")
    expires_in: int = Field(..., description="Access token expiry in seconds")
    refresh_expires_in: int | None = Field(None, description="Refresh token expiry in seconds")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "token_type": "bearer",
                    "expires_in": 3600,
                    "refresh_expires_in": 604800,
                }
            ]
        }
    }


# Reuse model schema — single source of truth (User model → UserResponse)
UserResponse = UserResponseSchema


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Service status")
    service: str = Field(..., description="Service name")


class ConnectionStatus(BaseModel):
    """Single connection status."""

    status: str = Field(..., description="connected | error | not_initialized | disabled")
    message: str | None = Field(None, description="Error or details")


class StatusResponse(BaseModel):
    """Real-time connection status for database, Redis, WebSocket."""

    service: str = Field(..., description="Service name")
    database: ConnectionStatus = Field(..., description="MySQL connection status")
    redis: ConnectionStatus = Field(..., description="Redis connection status")
    websocket: ConnectionStatus = Field(..., description="WebSocket config and availability")


class LogoutResponse(BaseModel):
    """Logout response."""

    message: str = Field(..., description="Confirmation message")


# Typed API response wrappers
UserApiResponse = ApiResponse[UserResponse]
TokenApiResponse = ApiResponse[TokenResponse]
