"""FastAPI dependencies: auth, config, etc."""
from typing import Annotated

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import TokenData, verify_token
from app.core.exceptions import UnauthorizedError

security = HTTPBearer(auto_error=False)


async def get_current_user_optional(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
) -> TokenData | None:
    """Optional auth: returns user if valid token, else None."""
    if not credentials:
        return None
    data = verify_token(credentials.credentials)
    return data


async def get_current_user(
    user: Annotated[TokenData | None, Depends(get_current_user_optional)],
) -> TokenData:
    """Required auth: raises 401 if no valid token."""
    if user is None:
        raise UnauthorizedError("Authentication required")
    return user
