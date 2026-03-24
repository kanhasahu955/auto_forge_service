# GraphQL — .graphql files

This folder holds `.graphql` schema and example files (SDL / reference only).

- **schema.graphql** — Schema definition (run `uv run python scripts/export_schema.py` to regenerate from Strawberry)
- **examples.graphql** — Example queries and mutations for Playground

Python resolvers, router, and config live in `app/graphql_config/`.
