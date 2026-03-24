"""GraphQL config — router, schema, context, types, queries, mutations."""

from app.graphql_config.schema import schema
from app.graphql_config.router import get_graphql_router

__all__ = ["schema", "get_graphql_router"]
