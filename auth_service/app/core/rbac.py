"""RBAC — role-based access control."""

from typing import Annotated

from fastapi import Depends

from app.enums.user_role import OrgRole, UserRole
from app.exceptions.auth import AuthError
from app.enums.error_code import ErrorCode
from app.models.user import User

from app.core.dependencies import get_current_user


def require_roles(*allowed: UserRole):
    """Dependency: require user to have one of the given roles."""

    async def _check(user: Annotated[User, Depends(get_current_user)]) -> User:
        try:
            user_role = UserRole(user.role)
        except ValueError:
            raise AuthError("Invalid role", status_code=403, code=ErrorCode.FORBIDDEN)
        if user_role == UserRole.SUPER_ADMIN:
            return user
        if user_role not in allowed:
            raise AuthError("Insufficient permissions", status_code=403, code=ErrorCode.FORBIDDEN)
        return user

    return _check


# Convenience dependencies
RequireAdmin = Annotated[User, Depends(require_roles(UserRole.ORG_ADMIN, UserRole.SUPER_ADMIN))]
RequireSuperAdmin = Annotated[User, Depends(require_roles(UserRole.SUPER_ADMIN))]
