"""GraphQL router — mount schema with context and playground."""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from strawberry.fastapi import GraphQLRouter

from app.core.config import get_config
from app.core.database import get_session_factory
from app.core.security import get_token_from_request
from app.graphql_config.context import GraphQLContext
from app.graphql_config.schema import schema
from app.models.user import User
from app.utils.security import TokenManager
from app.enums.token_type import TokenType
from sqlalchemy import select


async def get_graphql_context(request: Request, response: Response) -> GraphQLContext:
    """Build GraphQL context with session and optionally current user."""
    session = getattr(request.state, "db_session", None)
    if session is None:
        raise RuntimeError("Database session not set — GraphQL middleware required")

    user = None
    token = get_token_from_request(request)
    if token:
        user_id = TokenManager().decode(token, TokenType.ACCESS)
        if user_id:
            result = await session.execute(select(User).where(User.id == user_id))
            u = result.scalar_one_or_none()
            if u and u.is_active:
                user = u

    return GraphQLContext(session=session, user=user)


class GraphQLSessionMiddleware(BaseHTTPMiddleware):
    """Provide DB session for GraphQL requests."""

    def __init__(self, app, graphql_path: str = "graphql"):
        super().__init__(app)
        self._graphql_path = graphql_path
        self._factory = None  # Lazy: get after lifespan initializes DB

    async def dispatch(self, request: Request, call_next):
        if self._graphql_path not in request.url.path:
            return await call_next(request)
        if self._factory is None:
            self._factory = get_session_factory()
        session = self._factory()
        request.state.db_session = session
        try:
            response = await call_next(request)
            await session.commit()
            return response
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def get_graphql_router() -> GraphQLRouter:
    """Create GraphQL router with context."""
    cfg = get_config()
    return GraphQLRouter(
        schema,
        path="/graphql",
        context_getter=get_graphql_context,
    )
