"""GraphQL schema — combine queries and mutations."""

import strawberry

from app.graphql_config.mutations import Mutation
from app.graphql_config.queries import Query


schema = strawberry.Schema(query=Query, mutation=Mutation)
