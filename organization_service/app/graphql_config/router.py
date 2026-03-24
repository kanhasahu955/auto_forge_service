"""GraphQL router — mount schema with context."""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from strawberry.fastapi import GraphQLRouter

from app.core.database import get_session_factory
from app.graphql_config.context import GraphQLContext
from app.graphql_config.schema import schema


async def get_graphql_context(request: Request, response: Response) -> GraphQLContext:
    """Build GraphQL context with session."""
    session = getattr(request.state, "db_session", None)
    if session is None:
        raise RuntimeError("Database session not set — GraphQL middleware required")
    return GraphQLContext(session=session)


class GraphQLSessionMiddleware(BaseHTTPMiddleware):
    """Provide DB session for GraphQL requests."""

    def __init__(self, app, graphql_path: str = "graphql"):
        super().__init__(app)
        self._graphql_path = graphql_path
        self._factory = None

    async def dispatch(self, request: Request, call_next):
        if self._graphql_path not in request.url.path:
            return await call_next(request)
        if self._factory is None:
            self._factory = get_session_factory()
        async with self._factory() as session:
            request.state.db_session = session
            try:
                response = await call_next(request)
                await session.commit()
                return response
            except Exception:
                await session.rollback()
                raise


def get_graphql_router() -> GraphQLRouter:
    """Create GraphQL router with context."""
    return GraphQLRouter(
        schema,
        path="/graphql",
        context_getter=get_graphql_context,
    )
