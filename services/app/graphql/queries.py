"""GraphQL queries."""
import strawberry


@strawberry.type
class Query:
    @strawberry.field
    def hello(self) -> str:
        """Simple hello query."""
        return "Hello from Auto Forge API"

    @strawberry.field
    def health(self) -> str:
        """GraphQL health check."""
        return "ok"
