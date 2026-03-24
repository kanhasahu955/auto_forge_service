"""GraphQL context — session, request, auth."""

from strawberry.fastapi import BaseContext

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class GraphQLContext(BaseContext):
    """Context passed to all GraphQL resolvers. Inherits request, background_tasks, response from BaseContext."""

    session: AsyncSession
    user: User | None = None

    def __init__(self, session: AsyncSession, user: User | None = None):
        super().__init__()
        self.session = session
        self.user = user
