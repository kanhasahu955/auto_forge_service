"""GraphQL mutations."""
import strawberry


@strawberry.type
class Mutation:
    @strawberry.mutation
    def ping(self) -> str:
        """Simple ping mutation."""
        return "pong"
