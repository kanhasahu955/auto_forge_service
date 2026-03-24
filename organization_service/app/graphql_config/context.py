"""GraphQL context — session for resolvers."""

from strawberry.fastapi import BaseContext

from sqlalchemy.ext.asyncio import AsyncSession


class GraphQLContext(BaseContext):
    """Context passed to GraphQL resolvers. Session for DB access."""

    session: AsyncSession

    def __init__(self, session: AsyncSession):
        super().__init__()
        self.session = session
