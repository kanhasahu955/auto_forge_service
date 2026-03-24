"""GraphQL queries."""

import strawberry
from sqlalchemy import select

from app.core.config import get_config
from app.core.security import get_token_from_request
from app.enums.token_type import TokenType
from app.exceptions.auth import InvalidTokenError, NotAuthenticatedError
from app.graphql_config.context import GraphQLContext
from app.graphql_config.types import HealthInfo, UserType
from app.models.user import User
from app.utils.security import TokenManager


@strawberry.type(description="Root Query")
class Query:
    @strawberry.field(description="Health check - service status")
    async def health(self) -> HealthInfo:
        cfg = get_config()
        return HealthInfo(status="ok", service=cfg.app_name)

    @strawberry.field(description="Current authenticated user. Requires Bearer token or cookie.")
    async def me(self, info: strawberry.Info[GraphQLContext, None]) -> UserType:
        ctx = info.context
        if ctx.user is not None:
            return UserType.from_db(ctx.user)
        token = get_token_from_request(ctx.request)
        if not token:
            raise NotAuthenticatedError()
        user_id = TokenManager().decode(token, TokenType.ACCESS)
        if not user_id:
            raise InvalidTokenError()
        result = await ctx.session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or not user.is_active:
            raise InvalidTokenError()
        return UserType.from_db(user)
